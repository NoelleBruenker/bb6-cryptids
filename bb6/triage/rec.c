// rec TM MAXSTEPS SIDE EVERY : at every EVERY-th record break on SIDE (L/R), print "t state headoff tape"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define TAPE (1<<24)
static unsigned char tape[TAPE];
int main(int argc,char**argv){
  char*p=argv[1]; long long MAX=atof(argv[2]); char side=argv[3][0]; long ev=atol(argv[4]);
  int wr[6][2],mv[6][2],nx[6][2];
  for(int s=0;s<6;s++){for(int r=0;r<2;r++){ if(p[0]=='-'){nx[s][r]=-1;} else {wr[s][r]=p[0]-'0';mv[s][r]=p[1]=='R'?1:-1;nx[s][r]=p[2]-'A';} p+=3;} p++;}
  long long pos=TAPE/2,lo=pos,hi=pos,t=0,cnt=0; int st=0;
  while(t<MAX){ int r=tape[pos]; int n=nx[st][r]; if(n<0){printf("HALT %lld\n",t);return 0;}
    tape[pos]=wr[st][r]; pos+=mv[st][r]; st=n; t++;
    int rb=0; if(pos<lo){lo=pos; rb=(side=='L');} if(pos>hi){hi=pos; rb=(side=='R');}
    if(rb && (cnt++%ev)==0){ printf("%lld %c %lld ",t,'A'+st,pos-lo); for(long long i=lo;i<=hi;i++) putchar('0'+tape[i]); putchar('\n'); }
  }
}
