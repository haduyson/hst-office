/* Counts XDamage reports (raw rectangles) on the root window's subtree for N seconds: number, area, per 100 ms. */
#include <X11/Xlib.h>
#include <X11/extensions/Xdamage.h>
#include <stdio.h>
#include <stdlib.h>
#include <sys/time.h>
static double now(void){struct timeval t;gettimeofday(&t,0);return t.tv_sec+t.tv_usec/1e6;}
int main(int c,char**v){
  Display*d=XOpenDisplay(0); if(!d){fprintf(stderr,"no display\n");return 1;}
  Window w = c>2 ? strtoul(v[2],0,0) : DefaultRootWindow(d);
  double secs=atof(v[1]); int ev,er; XDamageQueryExtension(d,&ev,&er);
  Damage dm=XDamageCreate(d,w,XDamageReportRawRectangles);
  /* a new damage object reports the whole drawable once: drop that before counting */
  XSync(d,False); while(XPending(d)){XEvent e;XNextEvent(d,&e);}
  long n=0; double area=0; double t0=now(); long bursts=0; double last=0;
  while(now()-t0<secs){
    while(XPending(d)){XEvent e;XNextEvent(d,&e);
      if(e.type==ev+XDamageNotify){XDamageNotifyEvent*de=(XDamageNotifyEvent*)&e;
        n++; area+=(double)de->area.width*de->area.height; double t=now(); if(t-last>0.008) bursts++; last=t;}}
    struct timeval tv={0,2000}; select(0,0,0,0,&tv);
  }
  printf("{\"rects\":%ld,\"bursts\":%ld,\"area_px\":%.0f}\n",n,bursts,area);
  XDamageDestroy(d,dm); XCloseDisplay(d); return 0;}
