"""Bounded teaching shell. All files are virtual; host processes are never invoked."""
import ast, fnmatch, posixpath, shlex, re
from dataclasses import dataclass

class ShellError(ValueError):
    pass

@dataclass
class Result:
    stdout: str = ''
    status: int = 0

class ClassroomShell:
    def __init__(self, files, saved=None, stdin=''):
        saved=saved or {}
        self.files={self.resolve('/campus',k):v for k,v in files.items()}
        self.files.update({k:v for k,v in saved.get('files',{}).items() if k.startswith('/campus/work/')})
        self.dirs={'/campus','/campus/work'}
        for path in self.files:
            parent=posixpath.dirname(path)
            while parent.startswith('/campus'):
                self.dirs.add(parent)
                if parent=='/campus':break
                parent=posixpath.dirname(parent)
        self.dirs.update(d for d in saved.get('dirs',[]) if d.startswith('/campus/work/'))
        self.cwd=saved.get('cwd','/campus')
        if self.cwd not in self.dirs:self.cwd='/campus'
        self.env={k:str(v) for k,v in saved.get('env',{}).items() if k.isidentifier()}
        self.input=iter(stdin.splitlines())
        self.commands=[];self.reads=set();self.constructs=set();self.steps=0;self.depth=0

    @staticmethod
    def resolve(cwd,path):
        value=posixpath.normpath(path if path.startswith('/') else posixpath.join(cwd,path))
        if value!='/campus' and not value.startswith('/campus/'):
            raise ShellError('Only the virtual /campus workspace is accessible.')
        return value
    def path(self,path):return self.resolve(self.cwd,path)
    def tick(self):
        self.steps+=1
        if self.steps>1200:raise ShellError('Script step limit reached. Check your loop condition.')
    def read(self,path):
        value=self.path(path)
        if value not in self.files:raise ShellError('No such file: '+path)
        self.reads.add(value);return self.files[value]
    def write(self,path,text,append=False):
        value=self.path(path)
        if not value.startswith('/campus/work/'):raise ShellError('Evidence is read-only. Save output under /campus/work/.')
        if posixpath.dirname(value) not in self.dirs:raise ShellError('Parent directory does not exist: '+path)
        text=(self.files.get(value,'') if append else '')+text
        if len(text)>20000 or len(self.files)>100:raise ShellError('Workspace size limit reached.')
        self.files[value]=text
    def snapshot(self):
        if sum(len(v) for v in self.env.values())>12000:raise ShellError('Variable storage limit reached.')
        return {'cwd':self.cwd,'env':self.env,'files':{k:v for k,v in self.files.items() if k.startswith('/campus/work/')},'dirs':sorted(d for d in self.dirs if d.startswith('/campus/work/'))}

    @staticmethod
    def statements(code):
        parts=[];buffer=[];quote=None;depth=0;escape=False
        for char in code:
            if escape:buffer.append(char);escape=False;continue
            if char=='\\' and quote!="'":buffer.append(char);escape=True;continue
            if quote:
                buffer.append(char)
                if char==quote:quote=None
                continue
            if char in ('"',"'"):quote=char;buffer.append(char);continue
            if char=='(':depth+=1
            if char==')':depth-=1
            if depth<0:raise ShellError('Unmatched parenthesis.')
            if char in (';','\n') and depth==0:
                value=''.join(buffer).strip();buffer=[]
                if value and not value.startswith('#'):parts.append(value)
            else:buffer.append(char)
        if quote or depth:raise ShellError('Unclosed quote or substitution.')
        value=''.join(buffer).strip()
        if value and not value.startswith('#'):parts.append(value)
        result=[]
        for value in parts:
            for keyword in ('do','then','else'):
                if value.startswith(keyword+' '):result.extend([keyword,value[len(keyword)+1:].strip()]);break
            else:result.append(value)
        return result

    def parse(self,parts,index=0,ends=()):
        nodes=[]
        while index<len(parts):
            line=parts[index]
            if line in ends:return nodes,index,line
            if line.startswith('for '):
                words=shlex.split(line)
                if len(words)<4 or words[2]!='in' or not words[1].isidentifier():raise ShellError('Use for item in values; do ...; done.')
                if index+1>=len(parts) or parts[index+1]!='do':raise ShellError('Expected do after for.')
                body,end,closing=self.parse(parts,index+2,('done',))
                if closing!='done':raise ShellError('Missing done.')
                nodes.append(('for',words[1],re.split(r'\s+in\s+',line,maxsplit=1)[1],body));index=end+1
            elif line.startswith('while '):
                if index+1>=len(parts) or parts[index+1]!='do':raise ShellError('Expected do after while.')
                body,end,closing=self.parse(parts,index+2,('done',))
                if closing!='done':raise ShellError('Missing done.')
                nodes.append(('while',line[6:],body));index=end+1
            elif line.startswith('if '):
                if index+1>=len(parts) or parts[index+1]!='then':raise ShellError('Expected then after if.')
                yes,end,closing=self.parse(parts,index+2,('else','fi'));no=[]
                if closing=='else':no,end,closing=self.parse(parts,end+1,('fi',))
                if closing!='fi':raise ShellError('Missing fi.')
                nodes.append(('if',line[3:],yes,no));index=end+1
            elif line in ('do','done','then','else','fi'):raise ShellError('Unexpected '+line)
            else:nodes.append(('command',line));index+=1
        return nodes,index,None

    def arithmetic(self,text):
        try:root=ast.parse(text,mode='eval').body
        except SyntaxError as exc:raise ShellError('Invalid integer arithmetic.') from exc
        def calc(node):
            if isinstance(node,ast.Constant) and type(node.value) is int:return node.value
            if isinstance(node,ast.Name):return int(self.env.get(node.id,'0'))
            if isinstance(node,ast.UnaryOp) and isinstance(node.op,(ast.UAdd,ast.USub)):
                value=calc(node.operand);return -value if isinstance(node.op,ast.USub) else value
            if isinstance(node,ast.BinOp):
                a,b=calc(node.left),calc(node.right)
                if max(abs(a),abs(b))>10**9:raise ShellError('Arithmetic limit reached.')
                if isinstance(node.op,ast.Add):return a+b
                if isinstance(node.op,ast.Sub):return a-b
                if isinstance(node.op,ast.Mult):return a*b
                if isinstance(node.op,(ast.Div,ast.FloorDiv)):return a//b
                if isinstance(node.op,ast.Mod):return a%b
            raise ShellError('Use integer +, -, *, / or % only.')
        try:return str(calc(root))
        except (ValueError,ZeroDivisionError) as exc:raise ShellError('Invalid arithmetic value or division by zero.') from exc

    def expand(self,text):
        output=[];i=0;quote=None
        while i<len(text):
            char=text[i]
            if char in ('"',"'"):
                if quote==char:quote=None
                elif quote is None:quote=char
                output.append(char);i+=1;continue
            if char=='\\' and quote!="'" and i+1<len(text):output.extend([char,text[i+1]]);i+=2;continue
            if char!='$' or quote=="'":output.append(char);i+=1;continue
            if text.startswith('$((',i):
                end=text.find('))',i+3)
                if end<0:raise ShellError('Missing )).')
                self.constructs.add('arithmetic');output.append(self.arithmetic(text[i+3:end]));i=end+2;continue
            if text.startswith('$(',i):
                end=i+2;depth=1;inner_quote=None
                while end<len(text) and depth:
                    c=text[end]
                    if c in ('"',"'"):
                        if inner_quote==c:inner_quote=None
                        elif inner_quote is None:inner_quote=c
                    elif inner_quote is None:
                        if c=='(':depth+=1
                        if c==')':depth-=1
                    end+=1
                if depth:raise ShellError('Missing ) in substitution.')
                self.depth+=1
                if self.depth>8:raise ShellError('Substitution nesting limit reached.')
                self.constructs.add('substitution');value=self.pipeline(text[i+2:end-1]).stdout.rstrip('\n');self.depth-=1;i=end
            else:
                if i+1<len(text) and text[i+1]=='{':
                    end=text.find('}',i+2)
                    if end<0:raise ShellError('Missing }.')
                    name=text[i+2:end];i=end+1
                else:
                    end=i+1
                    while end<len(text) and (text[end].isalnum() or text[end]=='_'):end+=1
                    name=text[i+1:end]
                    if not name:output.append('$');i+=1;continue
                    i=end
                value=self.env.get(name,'')
            output.append(value.replace('\\','\\\\').replace('"','\\"') if quote=='"' else shlex.quote(value))
        return ''.join(output)

    def glob(self,word):
        if not any(c in word for c in '*?['):return [word]
        pattern=self.path(word).split('/');matches=[]
        for path in sorted(set(self.files)|self.dirs):
            components=path.split('/')
            if len(components)==len(pattern) and all(fnmatch.fnmatchcase(a,b) for a,b in zip(components,pattern)):
                matches.append(path if word.startswith('/') else posixpath.relpath(path,self.cwd))
        return matches or [word]

    def execute(self,nodes):
        result=Result()
        for node in nodes:
            self.tick();kind=node[0]
            if kind=='command':current=self.pipeline(node[1]);result.stdout+=current.stdout;result.status=current.status
            elif kind=='for':
                self.constructs.add('for');values=[]
                for word in shlex.split(self.expand(node[2])):values.extend(self.glob(word))
                if len(values)>100:raise ShellError('Loop item limit reached.')
                for value in values:
                    self.tick();self.env[node[1]]=value;current=self.execute(node[3]);result.stdout+=current.stdout;result.status=current.status
            elif kind=='while':
                self.constructs.add('while')
                while self.pipeline(node[1]).status==0:
                    self.tick();current=self.execute(node[2]);result.stdout+=current.stdout;result.status=current.status
            elif kind=='if':
                self.constructs.add('if');current=self.execute(node[2] if self.pipeline(node[1]).status==0 else node[3]);result.stdout+=current.stdout;result.status=current.status
            if len(result.stdout)>20000:raise ShellError('Output limit reached.')
        return result

    def pipeline(self,text):
        self.tick();assignment=text.split('=',1)
        if len(assignment)==2 and assignment[0].strip().isidentifier():
            values=shlex.split(self.expand(assignment[1]))
            if len(values)>1:raise ShellError('Quote variable values containing spaces.')
            self.env[assignment[0].strip()]=values[0] if values else '';self.constructs.add('assignment');return Result()
        lex=shlex.shlex(self.expand(text),posix=True,punctuation_chars='|<>;&');lex.whitespace_split=True;lex.commenters='#';tokens=list(lex)
        if not tokens:return Result()
        if any(t in ('&','&&','||','<<','<<<',';') for t in tokens):raise ShellError('Use new lines. Background jobs, &&, || and here-documents are unavailable.')
        groups=[[]]
        for token in tokens:
            if token=='|':groups.append([]);self.constructs.add('pipe')
            else:groups[-1].append(token)
        result=Result()
        for group in groups:
            if not group:raise ShellError('Missing pipeline command.')
            args=[];input_text=result.stdout;redirect=None;i=0
            while i<len(group):
                token=group[i]
                if token in ('<','>','>>'):
                    if i+1>=len(group):raise ShellError('Missing redirection filename.')
                    if token=='<':input_text=self.read(group[i+1]);self.constructs.add('input_redirect')
                    else:
                        redirect=(group[i+1],token=='>>');self.constructs.add('redirect')
                        if token=='>>':self.constructs.add('append')
                    i+=2
                else:args.append(token);i+=1
            result=self.command(args,input_text)
            if redirect:self.write(redirect[0],result.stdout,redirect[1]);result=Result('',result.status)
        return result

    def command(self,args,stdin):
        if not args:raise ShellError('Missing command.')
        cmd,*words=args;self.commands.append(cmd)
        if cmd=='pwd':return Result(self.cwd+'\n')
        if cmd=='cd':
            target=self.path(words[0] if words else '/campus')
            if target not in self.dirs:raise ShellError('No such directory: '+target)
            self.cwd=target;return Result()
        if cmd=='echo':
            quiet=bool(words and words[0]=='-n');return Result(' '.join(words[1:] if quiet else words)+('' if quiet else '\n'))
        if cmd=='printf':
            if not words:raise ShellError('printf needs a format.')
            fmt=words[0].replace('\\n','\n').replace('\\t','\t');values=iter(words[1:]);out='';i=0
            while i<len(fmt):
                if fmt[i]=='%' and i+1<len(fmt):
                    spec=fmt[i+1]
                    if spec=='%':out+='%'
                    elif spec in ('s','d'):out+=next(values,'')
                    else:raise ShellError('printf supports %s, %d and %%.')
                    i+=2
                else:out+=fmt[i];i+=1
            return Result(out)
        if cmd=='read':
            if len(words)!=1 or not words[0].isidentifier():raise ShellError('Use read variable_name.')
            try:self.env[words[0]]=next(self.input);return Result()
            except StopIteration:self.env[words[0]]='';return Result('',1)
        if cmd in ('[','test'):
            if cmd=='[':
                if not words or words[-1]!=']':raise ShellError('Missing closing ].')
                words=words[:-1]
            value=False
            if len(words)==2 and words[0] in ('-f','-d','-n','-z'):
                flag,arg=words;value=self.path(arg) in self.files if flag=='-f' else self.path(arg) in self.dirs if flag=='-d' else bool(arg) if flag=='-n' else not arg
            elif len(words)==3:
                a,op,b=words
                if op in ('=','==','!='):value=a!=b if op=='!=' else a==b
                else:
                    try:a,b=int(a),int(b)
                    except ValueError as exc:raise ShellError('Numeric tests need integers.') from exc
                    comparisons={'-eq':a==b,'-ne':a!=b,'-lt':a<b,'-le':a<=b,'-gt':a>b,'-ge':a>=b}
                    if op not in comparisons:raise ShellError('Unsupported test operator.')
                    value=comparisons[op]
            elif len(words)==1:value=bool(words[0])
            else:raise ShellError('Use a file, string or numeric test from the guide.')
            return Result('',0 if value else 1)
        if cmd=='ls':
            flags=[w for w in words if w.startswith('-')];paths=[w for w in words if not w.startswith('-')] or ['.'];out=[]
            if any(f not in ('-a','-l','-la','-al') for f in flags):raise ShellError('ls supports -a and -l.')
            for word in paths:
                path=self.path(word)
                if path in self.files:out.append(posixpath.basename(path));continue
                if path not in self.dirs:raise ShellError('No such directory: '+word)
                names=sorted({posixpath.basename(p) for p in set(self.files)|self.dirs if posixpath.dirname(p)==path and p!=path})
                if not any('a' in f for f in flags):names=[n for n in names if not n.startswith('.')]
                out.extend((('d ' if self.resolve(path,n) in self.dirs else 'f ')+n) if any('l' in f for f in flags) else n for n in names)
            return Result(''.join(line+'\n' for line in out))
        if cmd=='find':
            start=words[0] if words and not words[0].startswith('-') else '.';opts=words[1:] if words and not words[0].startswith('-') else words;pattern=None;kind=None;i=0
            while i<len(opts):
                if opts[i] not in ('-name','-type') or i+1>=len(opts):raise ShellError('find supports -name and -type f/d.')
                if opts[i]=='-name':pattern=opts[i+1]
                else:kind=opts[i+1]
                i+=2
            if kind not in (None,'f','d'):raise ShellError('find -type supports f or d.')
            base=self.path(start)
            if base not in self.dirs and base not in self.files:raise ShellError('No such path: '+start)
            out=[]
            for path in sorted(set(self.files)|self.dirs):
                if path!=base and not path.startswith(base+'/'):continue
                if pattern and not fnmatch.fnmatchcase(posixpath.basename(path),pattern):continue
                if kind=='f' and path not in self.files:continue
                if kind=='d' and path not in self.dirs:continue
                relative=posixpath.relpath(path,base);out.append(path if start.startswith('/') else start if relative=='.' else start.rstrip('/')+'/'+relative)
            return Result(''.join(line+'\n' for line in out))
        if cmd in ('mkdir','touch','cp','mv','rm'):
            parents=False
            if cmd=='mkdir' and words and words[0]=='-p':parents=True;words=words[1:]
            if not words:raise ShellError(cmd+' needs a path.')
            if cmd in ('cp','mv'):
                if len(words)!=2:raise ShellError(cmd+' needs source and destination.')
                source=self.path(words[0])
                if cmd=='mv' and not source.startswith('/campus/work/'):raise ShellError('Only scratch files can be moved.')
                self.write(words[1],self.read(words[0]))
                if cmd=='mv':del self.files[source]
            else:
                for word in words:
                    path=self.path(word)
                    if not path.startswith('/campus/work/'):raise ShellError('Only /campus/work/ is writable.')
                    if cmd=='mkdir':
                        if posixpath.dirname(path) not in self.dirs and not parents:raise ShellError('Missing parent directory; use mkdir -p.')
                        while path.startswith('/campus/work/'):
                            self.dirs.add(path)
                            if not parents:break
                            path=posixpath.dirname(path)
                    elif cmd=='touch':
                        if path not in self.files:self.write(word,'')
                    elif path in self.files:del self.files[path]
                    else:raise ShellError('No such scratch file: '+word)
            return Result()
        if cmd=='clear':return Result()
        if cmd=='help':return Result('pwd ls cd cat head tail grep find sort uniq wc echo printf read mkdir touch cp mv rm\nVariables, pipes, < > >>, for, if/else, while, [ tests ], $(command), $((arithmetic)).\n')
        if cmd not in ('cat','head','tail','grep','sort','uniq','wc'):raise ShellError('Unsupported command: '+cmd+'. Host commands and networking are unavailable. See the guide.')
        flags=[];paths=[];pattern=None;count=10;i=0
        if cmd=='grep':
            while i<len(words) and words[i].startswith('-'):flags.extend(list(words[i][1:]));i+=1
            if i>=len(words):raise ShellError('grep needs a text pattern.')
            pattern=words[i];i+=1
            if any(f not in 'invqcF' for f in flags):raise ShellError('grep supports -i -n -v -q -c -F.')
        while i<len(words):
            word=words[i]
            if cmd in ('head','tail') and word=='-n':
                if i+1>=len(words):raise ShellError('-n needs a count.')
                try:count=int(words[i+1])
                except ValueError as exc:raise ShellError('Use an integer line count.') from exc
                i+=2;continue
            if word.startswith('-') and word!='-':flags.extend(list(word[1:]))
            else:paths.extend(self.glob(word))
            i+=1
        if cmd in ('head','tail') and flags:raise ShellError('Use head/tail -n NUMBER.')
        if cmd=='sort' and any(f not in 'nru' for f in flags):raise ShellError('sort supports -n -r -u.')
        if cmd=='uniq' and any(f!='c' for f in flags):raise ShellError('uniq supports -c.')
        if cmd=='wc' and any(f not in 'lwc' for f in flags):raise ShellError('wc supports -l -w -c.')
        inputs=[(p,stdin if p=='-' else self.read(p)) for p in paths] if paths else [('',stdin)]
        text=''.join(value for _,value in inputs);lines=text.splitlines()
        if cmd=='cat':return Result(text)
        if cmd in ('head','tail'):
            if not 0<=count<=500:raise ShellError('Line count must be 0–500.')
            chosen=lines[:count] if cmd=='head' else lines[-count:] if count else [];return Result(''.join(line+'\n' for line in chosen))
        if cmd=='grep':
            out=[];matches=0
            for filename,value in inputs:
                found=[]
                for number,line in enumerate(value.splitlines(),1):
                    hay,needle=(line.lower(),pattern.lower()) if 'i' in flags else (line,pattern)
                    match=(needle in hay) if 'F' in flags else hay==needle[1:-1] if needle.startswith('^') and needle.endswith('$') else hay.startswith(needle[1:]) if needle.startswith('^') else hay.endswith(needle[:-1]) if needle.endswith('$') else needle in hay
                    if 'v' in flags:match=not match
                    if match:
                        matches+=1;found.append((filename+':' if len(inputs)>1 else '')+(str(number)+':' if 'n' in flags else '')+line)
                out.extend([(filename+':' if len(inputs)>1 else '')+str(len(found))] if 'c' in flags else found)
            return Result('' if 'q' in flags else ''.join(line+'\n' for line in out),0 if matches else 1)
        if cmd=='sort':
            try:lines.sort(key=(lambda line:float(line.strip())) if 'n' in flags else None,reverse='r' in flags)
            except ValueError as exc:raise ShellError('sort -n expects one number per line in this teaching shell.') from exc
            if 'u' in flags:lines=list(dict.fromkeys(lines))
            return Result(''.join(line+'\n' for line in lines))
        if cmd=='uniq':
            groups=[]
            for line in lines:
                if groups and groups[-1][0]==line:groups[-1][1]+=1
                else:groups.append([line,1])
            return Result(''.join((f'{n:7} ' if 'c' in flags else '')+line+'\n' for line,n in groups))
        out=[]
        for filename,value in inputs:
            counts={'l':value.count('\n'),'w':len(value.split()),'c':len(value.encode())};selected=[k for k in 'lwc' if k in flags] if flags else list('lwc')
            out.append(' '.join(str(counts[k]) for k in selected)+(' '+filename if filename else ''))
        return Result('\n'.join(out)+'\n')

    def run(self,code):
        if not isinstance(code,str) or len(code)>12000:raise ShellError('Script must be at most 12,000 characters.')
        try:
            nodes,_,_=self.parse(self.statements(code));result=self.execute(nodes)
            if len(result.stdout)>20000:raise ShellError('Output limit reached.')
            return result
        except (RecursionError,OverflowError) as exc:raise ShellError('Script nesting or numeric limit reached.') from exc
        except ValueError as exc:
            if isinstance(exc,ShellError):raise
            raise ShellError(str(exc)) from exc
