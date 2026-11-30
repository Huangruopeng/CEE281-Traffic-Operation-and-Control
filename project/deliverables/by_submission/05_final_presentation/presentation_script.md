# Final presentation script (Group 8, Nov 30, 2026)

Deck: https://claude.ai/artifact/AUR6uAovB4i4XLzCHzmxzW (main slides 1-14, backup B1-B11).

Limit: 12 minutes sharp for two people, then 3 minutes of questions. Spoken words: Ruopeng 748 (plus the 55 s demo
video), Seunghun 887. The times per slide are rough word-count guesses, not measured. Time the real run in rehearsal.
Each student answers questions on the components they own (slide B11).

| # | Slide | Speaker | Time |
|---|---|---|---|
| 1 | When Does an On-Ramp Merge Jam, and How Many Cooperative Automated Vehicles Prevent It? | Ruopeng | 15 s |
| 2 | Merges jam when demand exceeds what one lane carries | Ruopeng | 50 s |
| 3 | Question | Ruopeng | 50 s |
| 4 | Human drivers and the merge rule | Seunghun | 55 s |
| 5 | Two automated cars: one controller, with or without V2V | Seunghun | 95 s |
| 6 | Basic TMC: ALINEA ramp meter | Ruopeng | 50 s |
| 7 | Experiments: four questions, 30 runs per setting | Ruopeng | 45 s |
| 8 | About 60% CACC halves congestion | Seunghun | 65 s |
| 9 | What it looks like (same arrivals, seed 281) | Seunghun | 30 s |
| 10 | Why more than theory: braking waves | Seunghun | 110 s |
| 11 | Changed demand and failures | Ruopeng | 50 s |
| 12 | The ramp meter helps today and adds to CACC | Ruopeng | 30 s |
| 13 | Demo: same arrivals, three designs | Ruopeng | 75 s |
| 14 | Conclusions | Seunghun | 55 s |

---

## 1. When Does an On-Ramp Merge Jam, and How Many Cooperative Automated Vehicles Prevent It? (Ruopeng, about 15 s)

Key point: Greeting and the question.

Hello, we are Group 8, Ruopeng Huang and Seunghun Oh. Our question is when an on-ramp merge jams, and how many cooperative automated vehicles we need to stop that.

## 2. Merges jam when demand exceeds what one lane carries (Ruopeng, about 50 s)

Key point: A merge jams when demand exceeds what one lane carries; the time gap between cars sets that amount.

First, I will talk about why on-ramp merges jam. Where an on-ramp joins a freeway, ramp cars and mainline cars must share one lane. When more cars arrive than that lane can carry, a queue forms, and cars stop and go. How many cars the lane can carry depends on the time gap between cars. People keep about 1 second. Automated cars that talk to each other by radio are called CACC, and they keep 0.6 seconds. Automated cars with only a radar are called ACC, and they keep 1.1 seconds. The picture shows our road. Detector D1 is before the merge, and D2 is after it.

## 3. Question (Ruopeng, about 50 s)

Key point: Demand is 3% above what human drivers can carry; the question, the congestion test, 30 runs per setting, and the 31% prediction.

Now I will talk about our question. For 10 minutes, cars arrive at random, 1,900 per hour on the mainline and 700 from the ramp. That is 2,600 in total, 3 percent more than the lane can carry with human drivers. So our question is, how many CACC cars do we need so that the merge does not jam? And does ACC, without radio, help at all? We call a run congested when the average speed at D1 stays below 40 kilometers per hour for 2 minutes. Before we ran it, a standard formula for mixed traffic said about 31 percent CACC should be enough.

## 4. Human drivers and the merge rule (Seunghun, about 55 s)

Key point: Human driver model and merge rule; human drivers alone congest 97% of runs, with realistic waves.

I will talk about our model, starting with the human drivers. They use a standard car-following model, called the Intelligent Driver Model, with values from the textbook. A driver speeds up to 120 kilometers per hour and keeps about 1 second behind the car ahead. The merge rule has two cases, split at 40 kilometers per hour. Above 40, a ramp car merges only if the car behind it does not have to brake too hard. Below 40, when traffic is in a queue, cars from the two roads take turns, like a zipper. With only human drivers, 97 percent of runs congest. The stop-and-go waves move backward at about 16 kilometers per hour, like on real freeways.

## 5. Two automated cars: one controller, with or without V2V (Seunghun, about 95 s)

Key point: ACC and CACC run one controller; CACC adds the command of the car ahead over V2V, which lets it follow at 0.6 s.

Now I will talk about the automated cars, the main part of our design. Our cars use a real controller. We do not just make the gap shorter. ACC, the adaptive cruise control sold in cars today, has only a radar. It sees the car ahead brake only when the gap gets smaller, so it must keep 1.1 seconds or more. CACC also has a radio between cars, called V2V. Every 0.1 seconds, the car ahead sends how hard it will speed up or brake. So the car behind brakes at the same time, and 0.6 seconds is safe. Both automated cars use the same control law, from a 2011 CACC paper. It looks at the gap error, which is the actual gap minus the wanted gap, and at how fast this error changes, and it corrects both. The highlighted part is the command of the car ahead. The car gets it only with V2V. If the car ahead is human, or its last message is older than 0.3 seconds, this part becomes zero and the car drives as ACC. Speeding up and braking stay within the limits of the ACC standard, and the car uses emergency braking only if it must.

## 6. Basic TMC: ALINEA ramp meter (Ruopeng, about 50 s)

Key point: The ramp meter: what it measures, its rule, its bounds, the storage limit and the fallback.

Now I will talk about the second part of our design, traffic management, or TMC. It is a ramp meter, a traffic light on the ramp that lets cars in at a set rate. Every 30 seconds, it checks how busy the road is at detector D2, and changes the rate with ALINEA, the standard feedback rule. If D2 is below a target, it lets in more cars. If D2 is above it, it lets in fewer. The rate stays between 240 and 900 cars per hour. If the ramp is almost full, it lets cars in at the highest rate. If D2 stops working, it uses a fixed 600 cars per hour.

## 7. Experiments: four questions, 30 runs per setting (Ruopeng, about 45 s)

Key point: Four questions, and the slide that answers each.

Before the results, I will talk about our experiments. We ran about 4,800 simulations to answer four questions. First, how many CACC cars do we need? We change the share of CACC, ACC, and our mid-report CAV from 0 to 100 percent. Second, why do we need more than theory says? The first car in a line of 11 brakes, and we watch how the braking moves back. Third, what if things go wrong? We test more demand, lost messages, and a broken detector. Fourth, does a ramp meter help? We run each case 30 times, with different random arrivals.

## 8. About 60% CACC halves congestion (Seunghun, about 65 s)

Key point: Main result: about 60% CACC halves congestion, twice the theory's 31%; ACC never helps.

Now I will talk about our results, starting with the main one. The y-axis is the share of runs that congest, and the x-axis is the share of automated cars. With only human drivers, 97 percent of runs congest. With CACC, nothing changes up to 30 percent. Then it goes down. At 60 percent CACC, half of the runs congest, and at 90 percent, only 10 percent do. ACC without V2V never helps. It stays near 100 percent and makes the delay 60 to 100 percent longer. The gray line is our mid-report CAV. It overestimated the benefit, because its CAVs behind humans drove like humans, while a real CAV there has to drive like ACC. So with a real controller, we need about 60 percent CACC to cut congestion in half, not the 31 percent from theory.

## 9. What it looks like (same arrivals, seed 281) (Seunghun, about 30 s)

Key point: What congestion looks like in one run.

Here is what one run looks like. Each line is one car. The x-axis is time, and the y-axis is position. Red means slow, and the black line is the merge. With human drivers, the merge breaks down after 5 minutes, and the queue grows back almost 1 kilometer. With all cars on ACC, it is even worse. With 70 percent CACC, the merge never jams.

## 10. Why more than theory: braking waves (Seunghun, about 110 s)

Key point: CACC traffic breaks down at about 90% of its capacity, so 60% is needed; CAVs behind humans run as ACC and make braking grow.

Now I will talk about why we need 60 percent, and not the 31 percent that theory predicted. On the left, the x-axis is again the CACC share. The solid line is how many cars the lane can carry, from theory. It goes up with more CACC, because CACC cars follow each other at 0.6 seconds. It crosses our demand, the black line, at 31 percent, which was our prediction. But in our runs, CACC traffic breaks down earlier, at about 90 percent of that capacity. That is the dashed line. The dashed line crosses our demand at 60 percent, exactly where half of our runs congest. We later tested two other demands, and there traffic broke down at 82 to 86 percent of capacity. So why does CACC traffic break down early? The right figure shows a test of how braking moves back through a line of cars. Eleven cars drive at 90 kilometers per hour, and the first car slows down to 58. With human drivers, the tenth car behind it slows down only 0.7 times as much. With CACC, exactly as much. With ACC, almost twice as much. In mixed traffic, a CAV behind a human gets no V2V message, so it drives as ACC and makes every small braking at the merge bigger. That is why the merge jams before it reaches the capacity from theory, at about 90 percent of it in our runs.

## 11. Changed demand and failures (Ruopeng, about 50 s)

Key point: CACC tolerates partial message loss; losing all messages is safe but worse than human drivers, our failure case.

Now I will talk about how our results change with more demand and with failures. At 2,700 cars per hour, we need more CACC. With half CACC, 77 percent of runs congest. Losing 30 percent of messages changes almost nothing, because the next message arrives within 0.3 seconds. But if every message is lost or late, all CAVs drive as ACC. There is no crash, but every run congests, and the delay is 60 to 100 percent longer than with humans. That is our failure case. When detector D2 fails, the ramp meter uses its fixed rate, and 37 percent of runs congest instead of 33.

## 12. The ramp meter helps today and adds to CACC (Ruopeng, about 30 s)

Key point: The ramp meter works today and adds to CACC, because the extra cars wait on the ramp.

Now I will talk about what the ramp meter does. It works even today, without automated cars. On the left, with human drivers only, ALINEA cuts congested runs from 97 to 33 percent. With half CACC, it cuts them from 70 to 17 percent. On the right is one run. Without a meter, about 100 cars wait on the freeway. With the meter, about 25 wait on the ramp instead.

## 13. Demo: same arrivals, three designs (Ruopeng, about 75 s: 20 s, then the 55 s video)

Key point: Same arriving cars on three roads: human drivers jam at about 6 min, ACC at about 3 min with a longer queue, 70% CACC never.

Finally, I will show our demo. It uses the same simulator code as all our experiments. We show our road three times, with the same cars arriving. Top, human drivers. Middle, 70 percent CACC. Bottom, all ACC.
(Click the video.)
Watch the clock. At about 3 minutes, the ACC road breaks down first, at the merge. The human drivers are fine until about 6 minutes, and then their queue grows too. With 70 percent CACC, the same cars pass the merge without a queue. At 10 minutes, about 100 cars wait at the merge with human drivers and also with ACC, but the ACC queue started 3 minutes earlier and reaches back 1.2 kilometers. The middle road never has a queue.

## 14. Conclusions (Seunghun, about 55 s)

Key point: Three conclusions and the main limitation.

Now I will sum up our three findings. First, connection matters more than automation. Without V2V, automated cars make this merge worse. Second, capacity theory is too optimistic. CACC traffic needs 10 to 20 percent extra capacity, so we need about 60 percent CACC to cut congestion in half. Third, a ramp meter helps today, and it helps even more together with CACC. Our main limitation is the merge itself. In our model, the merge is a single point. So once it jams, only about 1,550 cars per hour get through, 37 percent below capacity. The Highway Capacity Manual expects a drop of only about 7 percent. So the delays in jammed runs are too high. Thank you. We are happy to take questions.

---

## Demo (Ruopeng)

1. Slide 13 holds the video (55 s, made by `python make_demo_video.py`, the same simulator code). It starts on a click and loops.
2. In Zoom, share the deck with "Optimize for video clip" on, so the video does not stutter.
3. Optional, only if asked in Q&A: the live view (`python run_live.py --port 8781`, open http://127.0.0.1:8781, run 4, seed 281) runs any setting.

## Likely questions

**Seunghun (vehicle model, merge rule, CAV controller, CAV experiments)**

- Why is your CAV more than a parameter change? A control law from a published 2011 CACC paper (Ploeg et al.) with radar inputs, one V2V input (the command of the CAV ahead), bounds (ISO 15622), a fallback to ACC when messages are missing or older than 0.3 s, a safety envelope and a 0.1 s command lag.
- What does the CAV know? Gap and speed of the car ahead (radar), its own speed and acceleration, and the command of the CAV ahead over V2V. No other vehicle, no future positions.
- Why study ACC if it needs a longer gap than humans? It is what is on the road today, and it is the same car and controller as CACC without the V2V term, so it isolates the value of communication. It is also what a CACC car becomes behind a human or when messages fail. Production ACC is built for comfort, not capacity; field tests find it string unstable (Gunter et al. 2020), as our platoon test does (1.98).
- Why 0.6 s and 1.1 s? 0.6 s: the CACC gap most drivers chose in field tests (Milanés 2014) and the course slide. 1.1 s: the shortest setting of production ACC (Shladover 2012).
- Why is CACC only neutral (1.00) in the platoon? The 2011 paper finds this law string stable only for gaps of at least 0.67 s with a 150 ms delay; 0.6 s is at the edge. Without the feedforward it amplifies (ACC 1.98).
- Why does it need 60% and not 31%? Capacity is a steady-state number; breakdown is about waves. CAVs behind humans run as ACC and amplify merge disturbances; all CACC cases congest from 0.9 of capacity (backup B8 for the capacity formula).
- Is 0.9 general? We found it after the runs, so we tested it on two new demands of 2,800 veh/h (prediction written first). The rule said 72% CACC; the runs needed 77% (mainline 2,100 + ramp 700) and 83% (1,900 + 900). So the margin grows with demand and with more merging, from 10% to about 18%: capacity plus a 10-20% margin predicts the needed share within about 0.1.
- Why did the mid-report CAV look better? It used the human 1.0 s gap behind humans and the well-damped IDM (amplification 0.85).
- Is braking up to 17 m/s² in the merge rule physical? It is a threshold on the IDM braking signal at low speed (MOBIL simulator); actual braking is capped at 9 m/s² and no run collides. Lowering it to 9 moves the queue to the ramp (B4).
- What is wrong with the merge? A single merge point: a jammed merge passes about 1,550 veh/h (-37%) while the IDM alone loses 9% and the HCM expects 7%; the fixes we tried starved the ramp (B10).

**Ruopeng (arrivals, detectors, ramp meter, experiments and checks, live view)**

- How is congestion defined? D1, 150 m before the merge: 30-s mean speed below 40 km/h for 4 intervals (2 min) in a row. Queued: upstream of the merge and slower than 40 km/h, or waiting at the entry or on the ramp.
- What does the ramp meter see? Only the D2 occupancy every 30 s (and the ramp queue count for the storage override). Bounds 240-900 veh/h; D2 lost -> fixed 600 veh/h (capacity minus mainline demand).
- How was the 13% target chosen? On 20 separate seeds (311-330), 11-19% tested, lowest delay without ramp overflow; evaluated on seeds 281-310.
- Why is ALINEA at 17% bad? 17% is the occupancy at capacity; D2 stays just below it before the breakdown, so the meter stays at the maximum rate (87% congested).
- Why ALINEA and not a fixed rate? At our constant demand a fixed 600 veh/h (about capacity minus mainline demand) does as well (30% congested, delay 7.6), because it is tuned to the known demand. With mainline 2,000 veh/h, fixed 600 gives 67% congested and 13.4 veh·h, ALINEA 60% and 9.9 veh·h: the feedback adapts (quick check, 30 seeds).
- How do you know the simulator is right? No queue without ramp traffic, detector counts equal a recount, conservation, time step 0.05/0.1/0.2 s gives the same verdicts, no collision in about 4,800 runs (B7).
- How uncertain are the numbers? 30 seeds; the congested share has a 95% interval of about ±15 points at middle shares; human-driver results depend on ramp-driver aggressiveness (re-check every 1 s: 97% -> 57%) (B4).
- Why do ACC cars also wait at the road entrance in the demo? ACC amplifies small disturbances (1.98): a car that enters a little close to the one ahead brakes, and the next car enters at that lower speed. With 100% ACC a slow zone forms at the entrance even without ramp traffic (5.7 veh·h vs 1.2 with human drivers). This is partly an effect of where our road starts, so we state ACC's delay as 60-100% above human drivers: 20.9 vs 10.1 veh·h measured, 15.6 vs 9.7 without the entrance queue. The entrance queue holds cars back from the merge, so the congested share at D1 is not overstated.
- What happens when all V2V messages are lost? Every CAV falls back to ACC: safe (no collision) but every run congests and delay is 60-100% above human drivers (B5).
