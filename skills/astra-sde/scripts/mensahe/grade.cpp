#include <cairo.h>
#include <cstdio>
#include <cstdlib>
#include <algorithm>
#include <cmath>
#include <cstring>
using namespace std;
struct Card { double a,b;const char *date,*title,*line;};
Card cards[]={
 {0,3.10,"18 DIS 2026     /     DAVAO","Ma’am, may mensahe kayo","kay BBM, Ma’am Vice?"},
 {3.50,7.08,"KAMPANYA     /     2022","“I love you, BBM!”",""},
 {7.12,11.65,"2022","UniTeam",""},
 {11.68,14.38,"25 MAYO 2022","Proklamasyon",""},
 {14.42,17.45,"19 HUNYO 2024","Nagbitiw si Sara sa Gabinete.",""},
 {17.48,19.55,"18 HULYO 2024","Paalam sa DepEd",""},
 {19.60,22.22,"SETYEMBRE 2024","“Hindi kami magkaibigan.”",""},
 {22.25,24.93,"11 OKTUBRE 2024","“I always thought that we were.”",""},
 {24.97,27.57,"11 OKTUBRE 2024","“But maybe I was deceived.”",""},
 {27.60,30.01,"23 NOBYEMBRE 2024","Binatikos ni Sara si Marcos.",""},
 {30.05,33.52,"5 PEBRERO 2025","Unang impeachment",""},
 {33.55,36.84,"25 HULYO 2025","Hinarang ng Korte Suprema","ang unang impeachment."},
 {36.87,40.06,"11 MAYO 2026","Ikalawang impeachment",""},
 {40.10,41.29,"SETYEMBRE 2026","“What can I do?”",""},
 {41.30,43.97,"SETYEMBRE 2026","“You cannot force anyone","to love you.”"},
 {44.00,47.61,"DISYEMBRE 2026","Paglilitis sa Senado",""},
 {47.65,50.14,"17 DISYEMBRE 2026","Ang botohan",""},
 {50.17,52.98,"17 DISYEMBRE 2026     /     15 BOTO","Hinatulang guilty si Sara.","Inalis siya sa puwesto."},
 {53.01,55.92,"18 DISYEMBRE 2026","Davao",""},
};
constexpr int W=720,H=1280;
unsigned char img[H][W][4], overlay[H][W][4],shade[H][W];
double unit(double x){return clamp(x,0.,1.);}
void type(cairo_t*c,const char*s,int y,int size,bool small,bool italic=false){
 cairo_select_font_face(c,small?"Helvetica Neue":(italic?"Georgia":"Baskerville"),italic?CAIRO_FONT_SLANT_ITALIC:CAIRO_FONT_SLANT_NORMAL,small?CAIRO_FONT_WEIGHT_BOLD:CAIRO_FONT_WEIGHT_NORMAL);
 cairo_text_extents_t box;
 double sp=small?2.5:0.;
 do{cairo_set_font_size(c,size--);cairo_text_extents(c,s,&box);}while(box.width+sp*strlen(s)>654);
 double x=360-(box.width+sp*(strlen(s)-1))*.5-box.x_bearing;
 if(small){
  cairo_set_source_rgb(c,.86,.72,.47);
  for(;*s;s++){char one[]={*s,0};cairo_move_to(c,x,y);cairo_show_text(c,one);cairo_text_extents(c,one,&box);x+=box.x_advance+sp;}
 }else{cairo_set_source_rgb(c,.99,.959,.884);if(strstr(s,"force anyone")){
    cairo_move_to(c,x+4,y);cairo_show_text(c,"“You cannot f");
    cairo_rel_move_to(c,-8,0);cairo_show_text(c,"orce anyone");
  }else{cairo_move_to(c,x,y);cairo_show_text(c,s);}}
}
void draw(int i){
 memset(overlay,0,sizeof(overlay));
 if(i<0)return;
 auto surf=cairo_image_surface_create_for_data(&overlay[0][0][0],CAIRO_FORMAT_ARGB32,W,H,W*4);
 auto c=cairo_create(surf); auto& d=cards[i];
 auto g=cairo_pattern_create_linear(0,770,0,1040);
 cairo_pattern_add_color_stop_rgba(g,0,.046,.04,.04,0);
 cairo_pattern_add_color_stop_rgba(g,.72,.033,.03,.029,.75);
 cairo_pattern_add_color_stop_rgba(g,1,.025,.023,.021,.92);
 cairo_set_source(c,g);cairo_paint(c);cairo_pattern_destroy(g);
 type(c,d.date,966,24,true);
 bool quote=i==1||(i>=6&&i<=8)||i==13||i==14;
 type(c,d.title,1043,i==2||i==18?65:(quote?53:50),false,quote);
 if(d.line[0])type(c,d.line,1100,quote?53:50,false,quote);
 cairo_destroy(c);cairo_surface_flush(surf);cairo_surface_destroy(surf);
}
int main(int argc, char **argv){
 const int frames = argc == 2 ? atoi(argv[1]) : 1839;
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){
 double r=pow((x-360)/382.,2)+pow((y-540)/544.,2);
 shade[y][x]=round(255*unit(1-.035*r-.035*r*r));
 }
 int prev=-1;unsigned int rng=425;
 for(int n=0;n<frames;n++){
 if(fread(img,1,sizeof img,stdin)!=sizeof img)return 2;
 int idx=-1;double alpha=0,t=n/30.;
 for(int j=0;j<int(sizeof(cards)/sizeof(cards[0]));j++){
 auto &s=cards[j];if(t>=s.a&&t<s.b){idx=j;alpha=min(j==0?1.0:unit((t-s.a)*7+.2),unit((s.b-t)*9));break;}}
 if(prev!=idx)draw(idx);prev=idx;
 int opacity=round(255*alpha),end=round(255*unit((frames-1-n)/12.));
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){
 unsigned char*p=img[y][x],*a=overlay[y][x];int f=shade[y][x];
 int inv=255-((a[3]*opacity+127)/255);
 rng=1664525u*rng+1013904223u;
 int grain=(y<90||y>945)?0:int(rng>>30)-2;
 for(int k=0;k<3;k++){
 int col=(int(p[k])*f+127)/255;
 col=(col*inv+int(a[k])*opacity+127)/255;
 p[k]=clamp((col+grain)*end/255,0,255);
 }}
 if(fwrite(img,1,sizeof img,stdout)!=sizeof img)return 3;
 }}
