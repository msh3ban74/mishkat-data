set -e
cd /home/claude/work/py
timeout 400 python3 build.py > b.log; grep -E "cont|promoted" b.log || true
TK=tk.pkl python3 taq.py > t.log; grep matched t.log
TK=tk.pkl python3 supp.py > s.log; head -2 s.log
python3 vit.py > vit.log; cut -c1-300 vit.log
python3 tver.py > /dev/null; python3 tver2.py > tv2.log; head -1 tv2.log
