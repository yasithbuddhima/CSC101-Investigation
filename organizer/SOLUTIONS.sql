-- CSC101 Second Edition — PRIVATE

-- 1 · The empty stage
SELECT report_id, witness_code FROM reports WHERE location='CS Auditorium' AND day='2026-08-14' AND category='missing cat';

-- 2 · Follow the pawprints
SELECT s.destination,s.clue_code FROM statements s JOIN reports r ON r.witness_code=s.witness_code WHERE r.report_id=47;

-- 3 · The snack trail
SELECT p.student_code,p.name,SUM(b.quantity) FROM people p JOIN purchases b ON b.student_code=p.student_code WHERE b.day='2026-08-14' AND b.item='fish bun' GROUP BY p.student_code,p.name HAVING SUM(b.quantity)>=3 ORDER BY p.student_code;

-- 4 · Theatre detective
SELECT sighting_id,seen_at,next_location FROM sightings WHERE location=(SELECT s.destination FROM statements s JOIN reports r ON r.witness_code=s.witness_code WHERE r.report_id=47) AND description='white cat with brown spots' AND day='2026-08-14' ORDER BY seen_at;

-- 5 · An innocent accomplice
SELECT p.student_code,p.name,b.booking_code FROM people p JOIN bookings b ON b.student_code=p.student_code WHERE b.location='Sandaluthalaya' AND b.day='2026-08-14' AND b.starts_at>'16:00' AND p.student_code IN (SELECT student_code FROM purchases WHERE day='2026-08-14' AND item='fish bun' GROUP BY student_code HAVING SUM(quantity)>=3) ORDER BY p.student_code;

-- 6 · The empty blue bench
SELECT m.message_code,m.hiding_spot,m.explanation FROM messages m JOIN bookings b ON b.booking_code=m.booking_code WHERE b.booking_code='B-729' AND b.location='Sandaluthalaya';

-- 7 · CCTV: Cat Clock Verification
SELECT e.event_id,c.location,datetime(e.recorded_at,printf('%+d seconds',-c.offset_seconds)) AS corrected_at
FROM camera_events e JOIN cameras c ON c.camera_id=e.camera_id
WHERE e.coat='white-brown' AND e.collar='blue' AND e.verified=1
AND datetime(e.recorded_at,printf('%+d seconds',-c.offset_seconds)) BETWEEN '2026-08-14 16:40:00' AND '2026-08-14 17:10:00'
ORDER BY corrected_at,e.event_id;

-- 8 · The rumour has nine lives
WITH ranked AS (
 SELECT *,ROW_NUMBER() OVER(PARTITION BY bulletin_id ORDER BY revision_no DESC) AS rn
 FROM bulletin_revisions WHERE edited_at<='2026-08-14 17:10:00'
) SELECT bulletin_id,revision_no,volunteer_code,destination FROM ranked
WHERE rn=1 AND status='active' AND subject='cat carrier' ORDER BY bulletin_id;

-- 9 · Everybody has a meeting
SELECT volunteer_code,name FROM volunteers WHERE carrier_trained=1
EXCEPT
SELECT v.volunteer_code,v.name FROM volunteers v JOIN duties d ON d.volunteer_code=v.volunteer_code
WHERE d.status='verified' AND d.starts_at<='2026-08-14 16:48:00' AND d.ends_at>='2026-08-14 16:52:00'
ORDER BY volunteer_code;

-- 10 · The purrfect emergency kit
WITH stock AS (SELECT volunteer_code,item,SUM(delta) AS qty FROM kit_ledger
WHERE happened_at<='2026-08-14 16:45:00' GROUP BY volunteer_code,item),
candidates AS (SELECT DISTINCT volunteer_code FROM kit_ledger)
SELECT c.volunteer_code,(SELECT SUM(min_qty) FROM kit_requirements) AS total_required_units
FROM candidates c WHERE NOT EXISTS (
 SELECT 1 FROM kit_requirements r WHERE COALESCE((SELECT s.qty FROM stock s
 WHERE s.volunteer_code=c.volunteer_code AND s.item=r.item),0)<r.min_qty)
ORDER BY c.volunteer_code;

-- 11 · The carrier cannot climb stairs
WITH RECURSIVE routes(destination,path_text,visited,minutes,hops) AS (
 SELECT 'Sandaluthalaya','Sandaluthalaya','|Sandaluthalaya|',0,0
 UNION ALL
 SELECT w.destination,r.path_text||' > '||w.destination,r.visited||w.destination||'|',r.minutes+w.minutes,r.hops+1
 FROM routes r JOIN walkways w ON w.origin=r.destination
 WHERE w.is_open=1 AND w.step_free=1 AND r.hops<4 AND r.minutes+w.minutes<=15
 AND instr(r.visited,'|'||w.destination||'|')=0
) SELECT path_text,destination,minutes FROM routes WHERE hops>0 AND destination IN
(SELECT location FROM refuges) ORDER BY minutes,path_text;

-- 12 · Operation: bring the lecturer home
WITH RECURSIVE
latest AS (SELECT *,ROW_NUMBER() OVER(PARTITION BY bulletin_id ORDER BY revision_no DESC) rn
 FROM bulletin_revisions WHERE edited_at<='2026-08-14 17:10:00'),
stock AS (SELECT volunteer_code,item,SUM(delta) qty FROM kit_ledger
 WHERE happened_at<='2026-08-14 16:45:00' GROUP BY volunteer_code,item),
routes(location,visited,minutes,hops) AS (
 SELECT 'Sandaluthalaya','|Sandaluthalaya|',0,0 UNION ALL
 SELECT w.destination,r.visited||w.destination||'|',r.minutes+w.minutes,r.hops+1
 FROM routes r JOIN walkways w ON w.origin=r.location
 WHERE w.is_open=1 AND w.step_free=1 AND r.hops<4 AND r.minutes+w.minutes<=15
 AND instr(r.visited,'|'||w.destination||'|')=0)
SELECT v.volunteer_code,v.name,f.location,
MIN(datetime('2026-08-14 16:52:00',printf('+%d minutes',r.minutes))) earliest_arrival,f.reunion_note
FROM volunteers v JOIN latest b ON b.volunteer_code=v.volunteer_code
JOIN refuges f ON f.location=b.destination JOIN routes r ON r.location=f.location
WHERE v.carrier_trained=1 AND b.rn=1 AND b.status='active' AND b.subject='cat carrier'
AND NOT EXISTS (SELECT 1 FROM duties d WHERE d.volunteer_code=v.volunteer_code AND d.status='verified'
 AND d.starts_at<='2026-08-14 16:48:00' AND d.ends_at>='2026-08-14 16:52:00')
AND NOT EXISTS (SELECT 1 FROM kit_requirements k WHERE COALESCE((SELECT s.qty FROM stock s
 WHERE s.volunteer_code=v.volunteer_code AND s.item=k.item),0)<k.min_qty)
AND datetime('2026-08-14 16:52:00',printf('+%d minutes',r.minutes)) BETWEEN f.staffed_from AND f.staffed_until
GROUP BY v.volunteer_code,v.name,f.location,f.reunion_note ORDER BY v.volunteer_code,f.location;
