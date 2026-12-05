<img width="615" height="207" alt="Screenshot 2026-12-05 114645" src="https://github.com/user-attachments/assets/046028ad-036c-494a-85ec-aa25d732f605" /># PVT-B-3-Minute-Psychomotor-Vigilance-Task-for-Attention-Assessment-
An open-source, low-latency implementation of the 3-Minute Brief Psychomotor Vigilance Task (PVT-B) built with Python and Pygame for cognitive, sleep, fatigue, and mindfulness research.
## Features
- **True PVT-B Mechanics:** 3-minute (180s) duration with randomized 2–5 second inter-stimulus intervals (ISI).
- **Scrolling Millisecond Counter:** Real-time red millisecond stopwatch with 1-second post-response feedback.
- **Low-Latency Input:** 120 FPS polling loop to minimize keyboard input delay and CPU overhead.
- **False Start & Lapse Detection:** Automatically flags early responses (`<100 ms` or during ISI) and lapses (`>500 ms` or missed trials).
- **Hands-Free Start:** 10-second automated countdown with automatic Windows foreground focus.
- **Ready-to-Analyze Output:** Saves trial-by-trial data to timestamped CSV files inside `PVT_Participant_Data/`.


## Example Output

Hello from the pygame community. https://www.pygame.org/contribute.html
Enter Participant ID: devasmita0512

--- SESSION RESULTS (devasmita0512) ---
Data saved to: pvt_data_devasmita0512_20261205_113913.csv
Total trials: 32
Mean Valid RT: 365.07 ms
Lapses (>500ms): 24
False Starts: 0

