#include <stdio.h>
#include <stdlib.h>
#include <string.h>
int W[6][2]={{1,0},{1,1},{1,0},{0,0},{1,0},{1,-1}};
int M[6][2]={{1,-1},{1,1},{1,1},{-1,1},{1,-1},{-1,0}};
int N[6][2]={{1,2},{2,4},{3,0},{4,5},{0,3},{3,-1}};
#define SZ 20000000
unsigned char *t;
char L[100000],R[100000],S[4];
int main(int c,char**v){long long steps=atoll(v[1]);t=calloc(SZ,1);
while(scanf("%s %s %s",L,S,R)==3){memset(t,0,SZ);long p=SZ/2;int n=strlen(L);
for(int i=0;i<n;i++)t[p-n+i]=L[i]-'0';int m=strcmp(R,"-")?strlen(R):0;for(int i=0;i<m;i++)t[p+i]=R[i]-'0';
int s=S[0]-'A';long long i;int halted=0;
for(i=0;i<steps;i++){int b=t[p];int ns=N[s][b];if(ns<0){halted=1;break;}t[p]=W[s][b];p+=M[s][b];s=ns;if(p<1||p>=SZ-1)break;}
printf("%s %lld\n",halted?"HALT":"run",i);fflush(stdout);}
return 0;}
