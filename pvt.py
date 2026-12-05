import os
import random
import time
from datetime import datetime
import pygame

if os.name == "nt":
    import ctypes


def force_window_focus():
    """Force Windows to give keyboard focus to the Pygame window."""
    if os.name == "nt":
        try:
            hwnd = pygame.display.get_wm_info()["window"]
            ctypes.windll.user32.SetForegroundWindow(hwnd)
            ctypes.windll.user32.SetFocus(hwnd)
        except Exception:
            pass


def main():
    participant_id = input("Enter Participant ID: ").strip() or "test"
    # Sanitize ID for safe filenames
    safe_id = "".join(c if c.isalnum() or c in ("-", "_") else "_" for c in participant_id)

    pygame.init()
    info = pygame.display.Info()
    WIDTH, HEIGHT = info.current_w, info.current_h
    screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.FULLSCREEN)
    clock = pygame.time.Clock()

    force_window_focus()

    BLACK = (0, 0, 0)
    WHITE = (255, 255, 255)
    RED = (255, 50, 50)
    YELLOW = (255, 255, 0)

    font_large = pygame.font.Font(None, int(HEIGHT * 0.15))
    font_small = pygame.font.Font(None, int(HEIGHT * 0.05))

    data_rows = []
    TEST_DURATION = 180  # 3 minutes in seconds

    def draw_text(text, font, color, y_offset=0):
        surface = font.render(text, True, color)
        rect = surface.get_rect(center=(WIDTH // 2, HEIGHT // 2 + y_offset))
        screen.blit(surface, rect)

    # --- 10-Second Countdown ---
    countdown_duration = 10
    countdown_start = time.time()

    while time.time() - countdown_start < countdown_duration:
        remaining = int(countdown_duration - (time.time() - countdown_start)) + 1

        screen.fill(BLACK)
        draw_text("PVT-B (3-Minute Test)", font_large, WHITE, -120)
        draw_text("Focus on the center.", font_small, WHITE, -20)
        draw_text("When the red counter starts, press SPACEBAR as fast as possible.", font_small, WHITE, 30)
        draw_text("Do not press before the numbers appear.", font_small, YELLOW, 80)
        draw_text(f"Starting in {remaining}...", font_large, RED, 200)
        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
                pygame.quit()
                return

        clock.tick(60)

    # --- Main PVT-B Loop ---
    start_time = time.time()
    trial_num = 0
    running = True

    while running and (time.time() - start_time < TEST_DURATION):
        trial_num += 1
        isi = random.uniform(2.0, 5.0)

        # PHASE 1: Inter-Stimulus Interval (ISI)
        screen.fill(BLACK)
        pygame.display.flip()

        isi_start = time.time()
        false_start = False

        while time.time() - isi_start < isi:
            clock.tick(120)
            for event in pygame.event.get():
                if event.type == pygame.QUIT or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
                    running = False
                    break
                if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                    false_start = True
                    break
            if false_start or not running:
                break

        if not running:
            break

        if false_start:
            screen.fill(BLACK)
            draw_text("False Start!", font_large, YELLOW)
            pygame.display.flip()

            fs_wait = time.time()
            while time.time() - fs_wait < 1.0:
                clock.tick(60)
                pygame.event.pump()

            elapsed = time.time() - start_time
            data_rows.append({
                "trial": trial_num,
                "isi": round(isi, 2),
                "rt_ms": 0,
                "trial_type": "false_start",
                "elapsed_sec": round(elapsed, 2),
            })
            continue

        # PHASE 2: Stimulus (Scrolling Counter)
        stim_start = time.time()
        responded = False
        rt_ms = 0

        while time.time() - stim_start < 3.0:
            clock.tick(120)
            rt_ms = (time.time() - stim_start) * 1000

            screen.fill(BLACK)
            draw_text(f"{int(rt_ms)}", font_large, RED)
            pygame.display.flip()

            for event in pygame.event.get():
                if event.type == pygame.QUIT or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
                    running = False
                    responded = True
                    break
                if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                    rt_ms = (time.time() - stim_start) * 1000
                    responded = True
                    break

            if responded:
                break

        if not running:
            break

        # PHASE 3: Feedback & Logging
        if not responded:
            trial_type = "lapse"
            rt_ms = 3000
        elif rt_ms < 100:
            trial_type = "false_start"
        elif rt_ms > 500:
            trial_type = "lapse"
        else:
            trial_type = "valid"

        screen.fill(BLACK)
        draw_text(f"{int(rt_ms)}", font_large, RED)
        pygame.display.flip()

        fb_wait = time.time()
        while time.time() - fb_wait < 1.0:
            clock.tick(60)
            pygame.event.pump()

        elapsed = time.time() - start_time
        data_rows.append({
            "trial": trial_num,
            "isi": round(isi, 2),
            "rt_ms": round(rt_ms, 2),
            "trial_type": trial_type,
            "elapsed_sec": round(elapsed, 2),
        })

    # --- End Screen (Non-Blocking) ---
    screen.fill(BLACK)
    draw_text("Experiment complete.", font_large, WHITE, -30)
    draw_text("Thank you for participating!", font_small, WHITE, 40)
    pygame.display.flip()

    end_wait = time.time()
    while time.time() - end_wait < 3.0:
        clock.tick(60)
        pygame.event.pump()

    pygame.quit()

    # --- Save CSV ---
    save_folder = "PVT_Participant_Data"
    os.makedirs(save_folder, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = os.path.join(save_folder, f"pvt_data_{safe_id}_{timestamp}.csv")

    with open(filename, "w", encoding="utf-8") as f:
        f.write("trial,isi,rt_ms,trial_type,elapsed_sec\n")
        for row in data_rows:
            f.write(f"{row['trial']},{row['isi']},{row['rt_ms']},{row['trial_type']},{row['elapsed_sec']}\n")

    # --- Print Summary ---
    valid_trials = [r["rt_ms"] for r in data_rows if r["trial_type"] == "valid"]
    lapses = sum(1 for r in data_rows if r["trial_type"] == "lapse")
    false_starts = sum(1 for r in data_rows if r["trial_type"] == "false_start")
    avg_rt = sum(valid_trials) / len(valid_trials) if valid_trials else 0

    print(f"\n--- SESSION RESULTS ({participant_id}) ---")
    print(f"Data saved to: {filename}")
    print(f"Total trials: {trial_num}")
    print(f"Mean Valid RT: {round(avg_rt, 2)} ms")
    print(f"Lapses (>500ms): {lapses}")
    print(f"False Starts: {false_starts}")


if __name__ == "__main__":
    main()
