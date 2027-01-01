set -e
cd /home/claude/work/py
python3 link.py > link.log; tail -2 link.log | cut -c1-200
python3 rijal.py > rijal.log
python3 extra2.py > x2.log
python3 pack.py > pack.log
python3 pack2.py > pack2.log
python3 emit.py > emit.log
python3 enc.py > enc.log
echo DONE
