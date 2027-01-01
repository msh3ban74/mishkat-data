set -e
python3 extra2.py > x2.log
python3 pack.py > pack.log
python3 pack2.py > pack2.log
python3 emit.py > emit.log
python3 enc.py > enc.log
python3 v8.py
cd ../out && python3 tools/verify_v8.py v8
