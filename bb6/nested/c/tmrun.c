#include <stdio.h>
#include <stdlib.h>
#include <string.h>
/* 1RB0LC_1RC1RE_1RD0RA_0LE0RF_1RA0LD_1LD--- ; states A..F = 0..5 ; halt = -1 */
int W[6][2]={{1,0},{1,1},{1,0},{0,0},{1,0},{1,0}};
int M[6][2]={{1,-1},{1,1},{1,1},{-1,1},{1,-1},{-1,0}};
int N[6][2]={{1,2},{2,4},{3,0},{4,5},{0,3},{3,-1}};
int main(int argc,char**argv){
  long long maxn=atoll(argv[1]); char buf[1<<20]; long long pos; int st;
  scanf("%s %lld %d",buf,&pos,&st);
  long long L=strlen(buf), SZ=1<<28; unsigned char*t=calloc(SZ,1); long long off=SZ/2;
  for(long long i=0;i<L;i++) t[off+i]=buf[i]-'0';
  long long p=off+pos; long long n=0;
  while(n<maxn){ int s=t[p]; int ns=N[st][s];
    if(ns<0){printf("HALT at step %lld\n",n+1);return 0;}
    t[p]=W[st][s]; p+=M[st][s]; st=ns; n++;
    if(p<=0||p>=SZ-1){printf("OOB %lld\n",n);return 0;} }
  printf("running after %lld steps\n",n); return 0; }
