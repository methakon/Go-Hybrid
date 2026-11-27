# Primary Mission: Kaggle Santa 2026 ($50,000 USD Prize)

Target Competition: santa-2026 (https://www.kaggle.com/competitions/santa-2026)
Context: Owner (Swarna Sekhar Dhar) has entered and submitted 'apex_v10_harvest_merge.csv' with publicScore 127186 (Rank ~384).

Action Plan for Autonomous Conductor:
1. Ensure workspace directory exists:
   `mkdir -p /home/ubuntu/projects/earnmoney/competitions/santa-2026`
2. Download competition dataset and extract if not present:
   `kaggle competitions download -c santa-2026 -p /home/ubuntu/projects/earnmoney/competitions/santa-2026`
   `unzip -o /home/ubuntu/projects/earnmoney/competitions/santa-2026/santa-2026.zip -d /home/ubuntu/projects/earnmoney/competitions/santa-2026/`
3. Inspect the puzzle format (`puzzles.csv`) and current submission format (`sample_submission.csv`).
4. Write Python optimization code to search for tighter permutations/solutions with lower total score (< 127186).
5. Have Qwen (via `ask_qwen`) rigorously verify that all puzzle constraints, valid word/move sequences, and formatting match Kaggle's evaluation specification.
6. Generate a new candidate submission CSV file.
7. Submit the new submission to Kaggle using `kaggle competitions submit -c santa-2026 -f <new_submission.csv> -m "DeepSeek-R1 + Qwen Santa 2026 Optimization"`.
8. Check submission status with `kaggle competitions submissions -c santa-2026` and record the result in `PROJECT_LOG.md`.
