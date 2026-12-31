"""mkops.py: opcode map (objdump of all 2048 prefixes) -> ops.h"""
import collections
N=collections.OrderedDict(); P=[]
for l in open('@BO3@/build/wf2/attack_models_b/sim/ops.txt'):
    p=l.split(); n=p[1] if len(p)>1 else 'bad'; n='bad' if n[0]=='.' else n; N.setdefault(n,len(N)); P.append(N[n])
L=list(N)
F={}
for n in L:
    f='RR'
    if n in 'brz brnz brhz brhnz stqa stqr bra lqa brasl br fsmbi brsl lqr il ilhu ilh iohl'.split(): f='RI16'
    elif n in 'ila hbra hbrr'.split(): f='RI18'
    elif n in 'selb shufb mpya fnms fma fms'.split(): f='RRR'
    elif n in 'ori orhi orbi sfi sfhi andi andhi andbi ai ahi stqd lqd xori xorhi xorbi cgti cgthi cgtbi hgti clgti clgthi clgtbi hlgti mpyi mpyui ceqi ceqhi ceqbi heqi'.split(): f='RI10'
    elif n in 'roti rotmi rotmai shli rothi rothmi rotmahi shlhi cbd chd cwd cdd rotqbii rotqmbii shlqbii rotqbyi rotqmbyi shlqbyi'.split(): f='RI7'
    elif n in 'cflts cfltu csflt cuflt'.split(): f='RI8'
    F[n]=f
p0='sfi sfhi sf bg sfh nor or and nand a cg ah ai ahi ori orhi orbi andi andhi andbi xori xorhi xorbi xor eqv andc orc cgt cgth cgtb cgti cgthi cgtbi clgt clgth clgtb clgti clgthi clgtbi ceq ceqh ceqb ceqi ceqhi ceqbi addx sfx cgx bgx selb il ilhu ilh ila iohl clz xsbh xshw xswd fcgt fceq fcmgt fcmeq nop heq heqi hgt hgti hlgt hlgti'.split()
p0b='rot rotm rotma shl roth rothm rotmah shlh roti rotmi rotmai shli rothi rothmi rotmahi shlhi cntb sumb absdb avgb'.split()
fp6='fa fs fm fma fnms fms'.split(); fp7='mpy mpyi mpyu mpyui mpyh mpyhh mpyhhu mpyhha mpyhhau mpys mpya cflts cfltu csflt cuflt fi'.split(); dp='dfa dfs dfm dfma dfms dfnms dfnma fesd frds'.split()
br='br bra brsl brasl bi bisl brz brnz brhz brhnz biz binz bihz bihnz iret bisled'.split(); ls='lqd lqx lqa lqr stqd stqx stqa stqr rdch wrch rchcnt'.split()
def tm(n):
    if n in p0: return 0,2
    if n in p0b: return 0,4
    if n in fp6: return 0,6
    if n in fp7: return 0,7
    if n in dp: return 0,13
    if n in ls: return 1,6
    if n in br: return 1,4
    if n in('lnop','hbrr','hbra','hbr','sync','dsync','stop','stopd'): return 1,1
    return 1,4
with open('@BO3@/build/wf2/attack_models_b/sim/ops.h','w',newline='\n') as g:
    g.write('enum { %s, NOPS };\n'%', '.join('I_'+n for n in L)); g.write('enum { F_RR, F_RI7, F_RI8, F_RI10, F_RI16, F_RI18, F_RRR };\n')
    g.write('static const char *const NAME[] = { %s };\n'%', '.join('"%s"'%n for n in L)); g.write('static const unsigned char FORM[] = { %s };\n'%', '.join('F_'+F[n] for n in L))
    g.write('static const unsigned char PIPE[] = { %s };\n'%', '.join(str(tm(n)[0]) for n in L)); g.write('static const unsigned char ILAT[] = { %s };\n'%', '.join(str(tm(n)[1]) for n in L)); g.write('static const unsigned char OPT[2048] = { %s };\n'%','.join(map(str,P)))
print(len(L))
