# Final presentation script (Group 8, Nov 30, 2026)

Deck: https://claude.ai/artifact/AUR6uAovB4i4XLzCHzmxzW (main slides 1-14, backup B1-B11).

Limit: 12 minutes sharp for two people, then 3 minutes of questions. The script below is about 11 min with
the demo video (Ruopeng about 5 min 35 s including the 80 s demo, Seunghun about 5 min 35 s; spoken words: Ruopeng 696,
Seunghun 716, at about 130 words per minute).
Each student answers questions on the components they own (slide B11).

| # | Slide | Speaker | Time |
|---|---|---|---|
| 1 | When Does an On-Ramp Merge Jam, and How Many Cooperative Automated Vehicles Prevent It? | Ruopeng | 10 s |
| 2 | Merges jam when demand exceeds what one lane carries | Ruopeng | 50 s |
| 3 | Question | Ruopeng | 45 s |
| 4 | Human drivers and the merge rule | Seunghun | 50 s |
| 5 | Two automated cars: one controller, with or without V2V | Seunghun | 80 s |
| 6 | Basic TMC: ALINEA ramp meter | Ruopeng | 35 s |
| 7 | Experiments: four questions, 30 runs per setting | Ruopeng | 35 s |
| 8 | About 60% CACC halves congestion | Seunghun | 45 s |
| 9 | What it looks like (same arrivals, seed 281) | Seunghun | 25 s |
| 10 | Why more than theory: braking waves | Seunghun | 75 s |
| 11 | Changed demand and failures | Ruopeng | 40 s |
| 12 | The ramp meter helps today and adds to CACC | Ruopeng | 35 s |
| 13 | Demo: same arrivals, three designs | Ruopeng | 80 s |
| 14 | Conclusions | Seunghun | 50 s |

---

## 1. When Does an On-Ramp Merge Jam, and How Many Cooperative Automated Vehicles Prevent It? (Ruopeng, about 10 s)

요지: 인사, 질문 한 줄.

Hello, we are Group 8, Ruopeng Huang and Seunghun Oh. Our question is when an on-ramp merge jams, and how many cooperative automated vehicles it takes to prevent that.

## 2. Merges jam when demand exceeds what one lane carries (Ruopeng, about 50 s)

요지: 합류부는 수요가 한 차로 용량을 넘으면 막힌다. 사람 1초, CACC 0.6초(V2V), ACC 1.1초. 도로 그림 소개.

Where an on-ramp joins a freeway, ramp and mainline cars must share one lane. When more cars arrive than that lane can carry, a queue forms and fills with stop-and-go waves. How much a lane carries depends mostly on the time gap to the car ahead: about one second for people. Cooperative adaptive cruise control, CACC, lets automated cars follow at 0.6 seconds, because the car ahead sends its state by vehicle-to-vehicle radio, V2V. Plain adaptive cruise control, ACC, has only a radar and keeps 1.1 seconds or more. We simulate this road: one lane, 2.5 kilometers, an on-ramp at 1.6 kilometers as the only bottleneck, and detectors D1 and D2.

## 3. Question (Ruopeng, about 45 s)

요지: 수요 2,600대는 사람 용량보다 3% 많음. 필요한 CACC 비율은? ACC는 도움이 되나? 정체 정의, 시드 30개, 사전 예측 31%.

Cars arrive at random for 10 minutes: 1,900 per hour on the mainline and 700 from the ramp, 2,600 in total. That is 3 percent more than the 2,519 the lane carries with human drivers. So our question: what share of CACC cars keeps the merge from congesting, and does ACC without communication help at all? We call a run congested when the 30-second mean speed at D1 stays below 40 kilometers per hour for 2 minutes, and we run every setting with 30 random seeds. Before running, the steady-state capacity told us that about 31 percent CACC should be enough.

## 4. Human drivers and the merge rule (Seunghun, about 50 s)

요지: 사람은 IDM, 합류는 MOBIL 안전 기준, 시속 40km 이하면 지퍼. 사람만이면 97% 정체.

Human drivers follow the Intelligent Driver Model with the textbook parameters. A driver accelerates toward 120 kilometers per hour and brakes when the gap is shorter than the desired gap, which grows with the 1-second time gap. A ramp car enters only if its new follower would not have to brake harder than the MOBIL safety limit. In a queue no gap is long enough, so below 40 kilometers per hour the two streams zip: one mainline car yields, one ramp car enters. With human drivers alone, 97 percent of runs congest at our demand, and the stop-and-go waves move backward at 15 to 17 kilometers per hour, as on real freeways.

## 5. Two automated cars: one controller, with or without V2V (Seunghun, about 80 s)

요지: 그림 세 줄(실제 비율): 사람 1.0초, ACC(레이더만) 1.1초, CACC(레이더+V2V) 0.6초. 둘 다 같은 Ploeg 법칙이고 차이는 V2V로 받는 앞차 명령 한 항뿐. 메시지 없으면 ACC, ISO 한계, 비상 제동.

Our automated car runs a real controller, not just a shorter gap. Compare the three rows. A human driver reacts to what they see and keeps about 1 second. ACC, the adaptive cruise control sold in cars today, has only a radar. It notices that the car ahead brakes only when the gap starts to shrink, so it must keep 1.1 seconds or more, longer than a human. CACC adds vehicle-to-vehicle radio: every 0.1 seconds the car ahead sends its acceleration command, so the follower brakes together with it and 0.6 seconds is safe. Both run the same control law from Ploeg and colleagues: it corrects the gap error, and the highlighted term, the command of the car ahead, exists only with V2V. If the car ahead is human, or the newest message is older than 0.3 seconds, that term drops out and the car runs as ACC. Commands stay between minus 3.5 and plus 2 meters per second squared, the ISO limits, with emergency braking if a gap would fall below 2 meters. Our mid-report CAV was only the human model with a shorter gap.

## 6. Basic TMC: ALINEA ramp meter (Ruopeng, about 35 s)

요지: 램프 미터 ALINEA: D2 점유율 입력, 240~900대/h, 저장 공간 초과 시 최대 방출, D2 끊기면 고정 600, 목표 13%는 별도 시드로 선택.

Our basic TMC is a ramp meter. Every 30 seconds it reads the occupancy at D2 and adjusts the release rate with ALINEA, always between 240 and 900 vehicles per hour. When the ramp storage is almost full, it releases at the maximum rate. When D2 data are lost, it falls back to a fixed 600 vehicles per hour. We chose the target occupancy, 13 percent, on 20 separate seeds, so it is not tuned on the runs we report.

## 7. Experiments: four questions, 30 runs per setting (Ruopeng, about 35 s)

요지: 실험은 네 가지 질문에 답한다: (1) CACC 몇 %? (8번) (2) 왜 이론보다 많이? (10번) (3) 고장 나면? (11번) (4) 램프 미터는? (12번). 설정마다 30번, 몇 번 막혔는지 보고. 검증 통과.

We ran about 4,800 simulations, 30 per setting, to answer four questions. How many CACC cars are needed? We vary the CAV share for CACC, ACC and our mid-report design. Why? A leader brakes in front of 10 followers. What if things go wrong? More demand, lost or late messages, a lost detector. And does a ramp meter help? The simulator also passes our checks, including no collision in any run.

## 8. About 60% CACC halves congestion (Seunghun, about 45 s)

요지: 핵심 결과: CACC 60%에서 정체 절반, ACC는 효과 없음, 이론 31%보다 훨씬 많이 필요.

This is the main result. Human drivers congest 97 percent of runs. With CACC, nothing changes up to 30 percent, then congestion falls: 70 percent of runs at half CAVs, 50 percent at 60 percent, 10 percent at 90 percent. ACC without V2V never helps; it stays near 100 percent and raises the delay by 60 to 100 percent. The gray line is our mid-report CAV, the IDM with a short gap. It looked better because it let CAVs behind humans drive like humans. So with a realistic controller, about 60 percent CACC is needed to halve congestion, not the 31 percent that capacity theory says.

## 9. What it looks like (same arrivals, seed 281) (Seunghun, about 25 s)

요지: 시공간도: 사람만이면 정체, ACC면 더 나쁨, CACC 70%면 원활.

Here is what that looks like for one seed. Each line is a car, red is slow, and the black line is the merge. Today the merge breaks down after 5 minutes and the queue grows to almost one kilometer. With all cars on ACC it is even worse. With 70 percent CACC the merge stays fluid.

## 10. Why more than theory: braking waves (Seunghun, about 75 s)

요지: 왼쪽: 가로축 CACC 비율, 세로축 시간당 차량. 이론 용량(실선)이 수요 2,600과 31%에서 만남 = 예측. 실제로는 용량의 90%(점선)에서 무너짐 → 60%에서 만남 = 실험에서 절반 정체되는 지점. 오른쪽: 10번째 차 감속 ÷ 앞차 감속: 사람 0.70, CACC 1.00, ACC 1.98. 사람 뒤 CAV는 ACC로 달려 흔들림을 키움.

Why 60 and not 31 percent? On the left, the x-axis is again the CACC share. The solid line is the lane capacity from theory: it grows with more CACC, because CACC pairs follow at 0.6 seconds. It crosses our demand, the black line, at 31 percent; that was our prediction. But in our runs, CACC traffic breaks down earlier, at about 90 percent of that capacity: the dashed line. The dashed line crosses our demand at 60 percent, exactly where half of our runs congest. At two other demands we tested afterwards, the margin was 14 to 18 percent. The reason is on the right: a leader brakes in front of 10 followers. Human drivers damp the braking, to 0.7 times at the tenth car. CACC passes it on unchanged. ACC almost doubles it. In mixed traffic, every CAV behind a human drives as ACC, and these cars amplify each disturbance at the merge.

## 11. Changed demand and failures (Ruopeng, about 40 s)

요지: 수요 변경과 실패: 메시지 30% 손실은 괜찮음, 전부 끊기면 안전하지만 지체 두 배. D2 끊김은 대체 규칙으로 버팀.

Next, changed demand and failures. At 2,700 vehicles per hour, CACC needs more cars: 77 percent of runs congest at half CAVs. Losing up to 30 percent of messages changes nothing, because the next message comes within 0.3 seconds. But if every message is lost or late, all CAVs fall back to ACC: no collision, but every run congests and delay is 60 to 100 percent higher than with humans. When detector D2 fails, the ramp meter falls back to its fixed rate and keeps most of its benefit.

## 12. The ramp meter helps today and adds to CACC (Ruopeng, about 35 s)

요지: 왼쪽 막대: 미터 켜면 사람 97→33%, CACC 50%는 70→17%. 오른쪽: 한 판에서 미터 없으면 본선에 약 100대 대기, 미터 있으면 램프에 약 25대가 대신 기다리고 본선은 안 막힘.

The ramp meter works today. On the left: with human drivers only, ALINEA cuts congested runs from 97 to 33 percent, about as much as 50 to 60 percent CACC. With half CACC, it cuts them from 70 to 17 percent. On the right is how, in one run: without a meter, about 100 cars end up waiting on the freeway. With the meter, about 25 cars wait on the ramp instead, and the freeway does not queue.

## 13. Demo: same arrivals, three designs (Ruopeng, about 80 s: 25 s, then the 55 s video)

요지: 같은 차량 도착을 세 도로에 동시에: 사람(6분에 정체), CACC 70%(정체 없음), ACC 100%(3분에 정체, 대기열 1.2 km).

Here is our demo, run with the same simulator code as every experiment: three copies of our road with exactly the same arriving cars. Top: human drivers. Middle: 70 percent CACC. Bottom: all cars on ACC. Gray cars are human, blue are CACC, orange are ACC, and the road turns red where traffic is slower than 40 kilometers per hour.
(Click the video.)
Watch the clock. At about 3 minutes, the ACC road breaks down first, at the merge. Human drivers hold until about 6 minutes, and then their queue grows too. With 70 percent CACC, the same cars pass the merge without a queue. At 10 minutes, about 100 cars wait at the merge with human drivers and also with ACC, but the ACC queue started 3 minutes earlier and reaches back 1.2 kilometers. The middle road never queues.

## 14. Conclusions (Seunghun, about 50 s)

요지: 결론 세 가지와 한계(합류부 용량 감소 37%).

To conclude. First, connection matters more than automation: without V2V, automated cars make this merge worse. Second, steady-state capacity is optimistic: CACC traffic needs 10 to 20 percent spare capacity, so about 60 percent CACC halves congestion. Third, a ramp meter helps today and adds to CACC. Our main limitation is the merge itself: it is a single point, so a jammed merge passes only about 1,550 vehicles per hour, a capacity drop of 37 percent, while the Highway Capacity Manual expects about 7 percent. So delays in jammed runs are overstated. Thank you; we are happy to take questions.

---

## Demo (Ruopeng)

1. Slide 13 holds the video (55 s, made by `python make_demo_video.py`, the same simulator code). It starts on a click and loops.
2. In Zoom, share the deck with "Optimize for video clip" on, so the video does not stutter.
3. Optional, only if asked in Q&A: the live view (`python run_live.py --port 8781`, open http://127.0.0.1:8781, run 4, seed 281) runs any setting.

## Likely questions

**Seunghun (vehicle model, merge rule, CAV controller, CAV experiments)**

- Why is your CAV more than a parameter change? A control law (Ploeg et al. 2011) with radar inputs, one V2V input (the command of the CAV ahead), bounds (ISO 15622), a fallback to ACC when messages are missing or older than 0.3 s, a safety envelope and a 0.1 s command lag.
- What does the CAV know? Gap and speed of the car ahead (radar), its own speed and acceleration, and the command of the CAV ahead over V2V. No other vehicle, no future positions.
- Why study ACC if it needs a longer gap than humans? It is what is on the road today, and it is the same car and controller as CACC without the V2V term, so it isolates the value of communication. It is also what a CACC car becomes behind a human or when messages fail. Production ACC is built for comfort, not capacity; field tests find it string unstable (Gunter et al. 2020), as our platoon test does (1.98).
- Why 0.6 s and 1.1 s? 0.6 s: the CACC gap most drivers chose in field tests (Milanés 2014) and the course slide. 1.1 s: the shortest setting of production ACC (Shladover 2012).
- Why is CACC only neutral (1.00) in the platoon? Ploeg finds this law string stable only for gaps of at least 0.67 s with a 150 ms delay; 0.6 s is at the edge. Without the feedforward it amplifies (ACC 1.98).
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
