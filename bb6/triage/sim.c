// Fast BB(6) TM simulator + tape-growth stats for triage.
// usage: sim MAXSTEPS < machines.txt   (one TM per line, std text format)
// out per machine: tm, halted/step, width, ones, nL, nR (record breaks per side),
//   growth exponent of width vs t, and last record-break intervals per side.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#define TAPE (1<<24)
static unsigned char tape[TAPE];
int main(int argc,char**argv){
  long long MAX=argc>1?atoll(argv[1]):100000000LL;
  char line[256];
  static long long recL[1<<16],recR[1<<16];
  while(fgets(line,sizeof line,stdin)){
    line[strcspn(line,"\r\n")]=0; if(strlen(line)<20) continue;
    int wr[8][2],mv[8][2],nx[8][2]; int ns=0;
    char*p=line;
    for(int s=0;s<8&&*p;s++){ for(int r=0;r<2;r++){
        if(p[0]=='-'||p[2]=='Z'||p[2]=='H'){wr[s][r]=1;mv[s][r]=1;nx[s][r]=-1;}
        else {wr[s][r]=p[0]-'0';mv[s][r]=p[1]=='R'?1:-1;nx[s][r]=p[2]-'A';}
        p+=3;} ns++; if(*p=='_')p++; else break;}
    memset(tape,0,TAPE);
    long long pos=TAPE/2,lo=pos,hi=pos,t=0; int st=0; long long nL=0,nR=0; int halted=0,oob=0;
    double lw[64],lt[64]; int nk=0; long long next=1024;
    while(t<MAX){
      int r=tape[pos]; int n=nx[st][r];
      if(n<0){halted=1;break;}
      tape[pos]=wr[st][r]; pos+=mv[st][r]; st=n; t++;
      if(pos<lo){lo=pos; if(nL<(1<<16))recL[nL]=t; nL++;}
      if(pos>hi){hi=pos; if(nR<(1<<16))recR[nR]=t; nR++;}
      if(pos<=0||pos>=TAPE-1){oob=1;break;}
      if(t==next&&nk<64){lw[nk]=log((double)(hi-lo+1));lt[nk]=log((double)t);nk++;next*=2;}
    }
    long long ones=0; for(long long i=lo;i<=hi;i++) ones+=tape[i];
    // growth exponent: slope of log width vs log t over second half of checkpoints
    double slope=NAN; int a=nk/2; if(nk-a>=3){double sx=0,sy=0,sxx=0,sxy=0;int m=nk-a;
      for(int i=a;i<nk;i++){sx+=lt[i];sy+=lw[i];sxx+=lt[i]*lt[i];sxy+=lt[i]*lw[i];}
      slope=(m*sxy-sx*sy)/(m*sxx-sx*sx);}
    // interval ratio on each side: last interval / previous interval
    double rL=NAN,rR=NAN;
    long long cL=nL<(1<<16)?nL:(1<<16), cR=nR<(1<<16)?nR:(1<<16);
    if(cL>=3) rL=(double)(recL[cL-1]-recL[cL-2])/(double)(recL[cL-2]-recL[cL-3]+1);
    if(cR>=3) rR=(double)(recR[cR-1]-recR[cR-2])/(double)(recR[cR-2]-recR[cR-3]+1);
    printf("%s\t%s\t%lld\t%lld\t%lld\t%lld\t%lld\t%.3f\t%.3f\t%.3f\n",line,
      halted?"HALT":oob?"OOB":"run",t,hi-lo+1,ones,nL,nR,slope,rL,rR);
    fflush(stdout);
  }
}
