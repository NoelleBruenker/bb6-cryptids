// print tape whenever head is at the rightmost visited cell (pos==hi) in a given state, between steps a..b
#include <stdio.h>
#include <stdlib.h>
#define TAPE (1<<22)
static unsigned char tape[TAPE];
int main(int argc,char**argv){
  char*p=argv[1]; long long A=atof(argv[2]),MAX=atof(argv[3]); int want=argv[4][0]=='*'?-1:argv[4][0]-'A'; int mode=argc>5?atoi(argv[5]):0;
  int wr[6][2],mv[6][2],nx[6][2];
  for(int s=0;s<6;s++){for(int r=0;r<2;r++){ if(p[0]=='-'){nx[s][r]=-1;} else {wr[s][r]=p[0]-'0';mv[s][r]=p[1]=='R'?1:-1;nx[s][r]=p[2]-'A';} p+=3;} p++;}
  long long pos=TAPE/2,lo=pos,hi=pos,t=0; int st=0;
  while(t<MAX){ int r=tape[pos]; int n=nx[st][r]; if(n<0){printf("HALT %lld\n",t);return 0;}
    tape[pos]=wr[st][r]; pos+=mv[st][r]; st=n; t++;
    if(pos<lo)lo=pos; if(pos>hi)hi=pos;
    int hit = mode==0 ? (pos==hi && (want<0||st==want)) : (pos==lo+mode && st==want);
    if(t>=A && hit){ printf("%lld %c %lld ",t,'A'+st,pos-lo); for(long long i=lo;i<=hi;i++) putchar('0'+tape[i]); putchar('\n'); }
  }
}
