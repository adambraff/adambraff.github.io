#define _GNU_SOURCE
/* Counts resident births by month, mother's age and birth order from fixed-width natality records on stdin.
   argv: month age restatus order weight(0=none) ageAdd fixedWeight ; 1-based columns. Output: month,age,order,count */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static double C[13][60][10];
int main(int c,char**v){int mo=atoi(v[1])-1,ag=atoi(v[2])-1,rs=atoi(v[3])-1,lb=atoi(v[4])-1,wt=atoi(v[5])-1,add=atoi(v[6]);double fw=atof(v[7]);
 char*b=0;size_t cap=0;ssize_t L;double n=0,f=0,bad=0;while((L=getline(&b,&cap,stdin))>0){ /* getline, because 1978-79 contain NUL bytes */if(L<=mo+1||L<=ag+1||L<=lb){bad++;continue;}
  if(b[rs]=='4'){f++;continue;}
  int m=(b[mo]==' '?0:b[mo]-'0')*10+b[mo+1]-'0',a=(b[ag]==' '?0:b[ag]-'0')*10+b[ag+1]-'0'+add,o=b[lb]-'0';
  if(m<1||m>12)m=0;if(a<10||a>59)a=59;if(o<1||o>9)o=9;double w=fw;if(wt>=0)w=(b[wt]>='1'&&b[wt]<='9')?b[wt]-'0':1;C[m][a][o]+=w;n+=w;}
 for(int m=0;m<13;m++)for(int a=0;a<60;a++)for(int o=0;o<10;o++)if(C[m][a][o])printf("%d,%d,%d,%.0f\n",m,a,o,C[m][a][o]);
 fprintf(stderr,"resident %.0f foreign %.0f short %.0f\n",n,f,bad);}
