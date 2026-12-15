#include <stdio.h>
#include <stdlib.h>
#define TAPE (1<<22)
static unsigned char tape[TAPE];
int main(int argc,char**argv){
  char*p=argv[1]; long long A=atof(argv[2]),MAX=atof(argv[3]); int side=argv[4][0];
  int wr[6][2],mv[6][2],nx[6][2];
  for(int s=0;s<6;s++){for(int r=0;r<2;r++){ if(p[0]=='-'){nx[s][r]=-1;} else {wr[s][r]=p[0]-'0';mv[s][r]=p[1]=='R'?1:-1;nx[s][r]=p[2]-'A';} p+=3;} p++;}
  long long pos=TAPE/2,lo=pos,hi=pos,t=0; int st=0;
  long long ext=pos, extt=0; int extst=0; int phase=0; static unsigned char snap[1<<16]; long long slo=0,shi=0;
  // phase 0: looking for leftmost point (we're left of mid), phase 1: rightmost
  while(t<MAX){ int r=tape[pos]; int n=nx[st][r]; if(n<0){printf("HALT %lld\n",t);return 0;}
    tape[pos]=wr[st][r]; pos+=mv[st][r]; st=n; t++;
    if(pos<lo)lo=pos; if(pos>hi)hi=pos;
    long long mid=(lo+hi)/2;
    int want = (side=='L')? (pos<ext) : (pos>ext);
    int region = (side=='L')? (pos<mid):(pos>mid);
    if(region && (want || ext==-1)){ ext=pos; extt=t; extst=st; if(t>=A){ slo=lo;shi=hi; for(long long i=lo;i<=hi;i++) snap[i-lo]=tape[i]; } }
    if(!region && ext!=-1){ if(extt>=A){ printf("%lld %c %lld ",extt,'A'+extst,ext-slo); for(long long i=0;i<=shi-slo;i++) putchar('0'+snap[i]); putchar('\n'); } ext=-1; }
  }
}
