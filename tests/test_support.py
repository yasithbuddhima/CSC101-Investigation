"""Set private temporary runtime data before any server module is imported."""
import atexit,os,tempfile
TEMP=tempfile.TemporaryDirectory(prefix='csc101-tests-')
os.environ['CSC_DATA_DIR']=TEMP.name
atexit.register(TEMP.cleanup)
