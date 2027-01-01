import pickle,random,sys
for b in sys.argv[2:]:
    new,why,TJ,log,by=pickle.load(open(f'/home/claude/work/audit/fix_{b}.pkl','rb')); random.seed(int(sys.argv[1]))
    c=[n for n in why if why[n]['cut']]; i=[n for n in why if why[n]['ins']]; print('==',b,'cut',len(c),'ins',len(i))
    for n in random.sample(c,min(5,len(c))): print('  CUT',n,why[n]['cut'][0][:110].replace('\n','|'),'…',new[n][-50:].replace('\n','|'))
    for n in random.sample(i,min(9,len(i))): print('  INS',n,[x[:130] for x in why[n]['ins']][:3])
