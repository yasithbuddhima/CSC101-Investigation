-- Edition 3 — PRIVATE SQL SOLUTIONS

-- Tryout: The Rehearsal / A warm-up report
SELECT report_id,location FROM reports WHERE category='practice' ORDER BY report_id;

-- Tryout: The Rehearsal / Know the helpers
SELECT person_id,name FROM people WHERE role='volunteer' ORDER BY person_id;

-- Tryout: The Rehearsal / Count the snacks
SELECT SUM(quantity) AS total FROM purchases WHERE item='fish bun';

-- Tryout: The Rehearsal / A friendly join
SELECT p.name,s.location FROM sightings s JOIN people p ON p.person_id=s.person_id WHERE s.sighting_id=1;

-- CSC101:Investigation / The guest lecturer vanishes
SELECT report_id,location,description FROM reports WHERE day='2026-08-14' AND category='missing cat' ORDER BY report_id;

-- CSC101:Investigation / Only our white-and-brown friend
SELECT DISTINCT location FROM sightings WHERE cat_description='white with brown spots' AND confidence='confirmed' ORDER BY location;

-- CSC101:Investigation / Who saw the theatre entrance?
SELECT p.name,s.seen_at FROM sightings s JOIN people p ON p.person_id=s.person_id WHERE s.location='Ruhuna Wala' AND s.confidence='confirmed' ORDER BY s.seen_at,p.name;

-- CSC101:Investigation / Follow the fish buns
SELECT person_id,SUM(quantity) AS total FROM purchases WHERE item='fish bun' AND paid=1 GROUP BY person_id HAVING SUM(quantity)>=3 ORDER BY person_id;

-- CSC101:Investigation / The terrace reservation
SELECT p.name,b.booking_id FROM bookings b JOIN people p ON p.person_id=b.person_id WHERE b.location='Sandaluthalaya' AND b.starts_at>='16:00' AND b.cancelled=0 ORDER BY b.booking_id;

-- CSC101:Investigation / Messages with a handle
SELECT message_id,body FROM messages WHERE body LIKE '%carrier%' ORDER BY message_id;

-- CSC101:Investigation / Who has no snack alibi?
SELECT p.person_id,p.name FROM people p LEFT JOIN purchases b ON b.person_id=p.person_id WHERE p.role='volunteer' AND b.purchase_id IS NULL ORDER BY p.person_id;

-- CSC101:Investigation / Count delivered water
SELECT destination,SUM(quantity) AS total FROM deliveries WHERE status='delivered' AND item='water' GROUP BY destination ORDER BY destination;

-- CSC101:Investigation / Two independent leads
SELECT person_id FROM sightings WHERE location='Sandaluthalaya' AND confidence='confirmed' INTERSECT SELECT person_id FROM bookings WHERE purpose='carrier' AND cancelled=0 ORDER BY person_id;

-- CSC101:Investigation / The unfinished delivery
SELECT p.person_id,p.name FROM people p WHERE p.role='volunteer' AND NOT EXISTS (SELECT 1 FROM deliveries d WHERE d.person_id=p.person_id AND d.status='delivered') ORDER BY p.person_id;

-- CSC101:Investigation / The smallest useful order
SELECT delivery_id,destination,quantity FROM deliveries WHERE item='towel' AND status='delivered' AND quantity>=2 ORDER BY quantity,delivery_id LIMIT 1;

-- CSC101:Investigation / The welfare desk receipt
SELECT p.name,m.body FROM messages m JOIN people p ON p.person_id=m.person_id WHERE m.subject='reunion' ORDER BY m.message_id;
