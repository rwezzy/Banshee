// Millimetres. All parts in print orientation. Override part with -D.
part="face";
$fn=32;
module rail(x1,y1,x2,y2,w){
 hull(){translate([x1,y1])circle(d=w);translate([x2,y2])circle(d=w);}
}
module pad(x,y,w,h,r=2){
 hull() for(i=[-1,1],j=[-1,1])translate([x+i*(w/2-r),y+j*(h/2-r)])circle(r);
}
// All outlines assume the front faces the scene, USB exits behind the deck.
module plate2d(){
 for(s=[-1,1]){
   rail(s*47,4,s*47,84,6);
   rail(s*47,10,s*18,52,4);
   rail(s*47,84,s*18,52,4);
 }
 rail(-47,6,47,6,8);
 rail(-47,84,47,84,4);
 for(x=[-47,-18,18,47],y=[24,84]) if(abs(x)==47 || y==84)
   pad(x,y,20,35);
 pad(0,52,88,32);
}
module face(){
 linear_extrude(2.4) difference(){
   plate2d();
   for(x=[-47,-18,18,47],y=[24,84]) if(abs(x)==47 || y==84){
     translate([x,y])circle(d=9);
     for(s=[-1,1])rail(x,y+s*7.7,x,y+s*14,4.8);
   }
   for(x=[-22,22],s=[-1,1])rail(x,52+s*10,x,52+s*12,4.8);
   for(x=[-32,0,32])rail(x-5,52,x+5,52,9);
 }
}
module deck(){
 linear_extrude(2.4) difference(){
   union(){
     for(x=[-49,-24,24,49])rail(x,-12,x,83,5);
     for(y=[-12,0,15,66,83])rail(-49,y,49,y,5);
     for(x=[-42,42])pad(x,0,20,18);
     for(x=[-24,24],s=[-1,1],y=[23,64])
       pad(x+s*16,y,18,10);
     for(y=[23,64])rail(-48,y,48,y,5);
   }
   for(x=[-24,24],s=[-1,1],y=[23,64])
     rail(x+s*12,y,x+s*20,y,4.8);
 }
 for(x=[-42,42],s=[-1,1])translate([x-9,s*4.4-1.8,2.39])cube([18,3.6,12]);
 // Raised saddles leave the pin rows and USB ends open.
 for(x=[-24,24],y=[23,64])translate([x-5,y-3,2.39])cube([10,6,6]);
}
// Push onto deck's front/rear 5 mm perimeter rail. Slot runs horizontally
// in use; print on its long end for support-free jaws.
module foot(){linear_extrude(12)polygon([[0,0],[12,0],[12,6],[4,6],[4,8.8],[10,8.8],[10,10.8],[0,10.8]]);}
module key(){linear_extrude(12)polygon([[0,0],[1,0],[2.9,16],[0,16]]);}
// Coarse printed screw with continuous helical flanks, 2 mm pitch.
module screwform(h,clearance=0){
 n=36; k=ceil(h/.16);
 pts=[for(j=[0:k],i=[0:n-1])let(z=h*j/k,a=i*360/n,
 phase=z/2-i/n, f=phase-floor(phase),r=2.18+0.8*min(1,max(0,(0.45-abs(f-.5))*3))+clearance)
 [r*cos(a),r*sin(a),z]];
 sides=[for(j=[0:k-1],i=[0:n-1])each let(a=j*n+i,b=j*n+(i+1)%n)
 [[a,a+n,b+n],[a,b+n,b]]];
 polyhedron(pts,concat(sides,[[for(i=[0:n-1])i],[for(i=[n-1:-1:0])k*n+i]]),convexity=8);
}
module retainer(long=false){
 linear_extrude(1.8)hull(){circle(d=6.8);translate([3.7,0])circle(d=4.8);}
 translate([0,0,1.79])scale([.71,.71,1])screwform(long?16:10);
}
module smallnut(){difference(){cylinder(d=8.8,h=3.8,$fn=6);translate([0,0,-.2])scale([.71,.71,1])screwform(4.4,.44);}}
module hardware(){
 for(i=[0:23]){
   x=(i%8)*11; y=floor(i/8)*22;
   translate([x,y])retainer(i>=16);
   translate([x,y+9])smallnut();
 }
 for(i=[0:3])translate([i*15,67])foot();
 for(i=[0:1])translate([63+i*7,67])key();
}
if(part=="face")face();
if(part=="deck")deck();
if(part=="hardware")hardware();
if(part=="sample"){retainer();translate([14,0])smallnut();}
// Optional breadboard cradle. Jaws slide across width and capture the plastic base.
module breadtray(){
 linear_extrude(2.4)difference(){
  union(){
   for(y=[-31,31])rail(-34,y,34,y,10);
   for(x=[-34,0,34])rail(x,-31,x,31,5);
  }
  for(y=[-31,31],s=[-1,1])rail(s*15,y,s*34,y,4.8);
 }
}
if(part=="breadboard"){breadtray();for(i=[0:3]){
 translate([-26+i*16,44])retainer(true);translate([-26+i*16,54])smallnut();
 translate([-32+i*17,63])foot();
}}
// One physical fit check for a delivered microphone or ranging breakout.
if(part=="fit-check"){
 intersection(){face();translate([-57.1,6.4,-1])cube([20.2,35.2,5]);}
 for(i=[0,1]){translate([-25+i*14,14])retainer();translate([-25+i*14,26])smallnut();}
}
