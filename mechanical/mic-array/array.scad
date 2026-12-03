// Banshee. Millimetres; the open ends of all four pockets point toward +Y.
part="array";
$fn=24;
module bar(a,b,w,h){
    hull() for(p=[a,b]) translate([p[0],p[1],0]) cylinder(h=h,d=w);
}
// A back ledge, vertical wall, and printable 45-degree front retaining lip.
// The inside edges flare from 5.9 to 9.1 mm off centre.
module side(){
    multmatrix([[1,0.20,0,7.3],[0,1,0,0],[0,0,1,0],[0,0,0,1]])
    translate([0,9,0]) rotate([90,0,0]) linear_extrude(16)
        polygon([[-1.25,0],[1.6,0],[1.6,3.8],[-0.75,3.8],[0,3.05],[0,1.2],[-1.25,1.2]]);
}
module pocket(){
    side();
    mirror([1,0,0]) side();
    bar([-6.5,-7],[6.5,-7],2.5,1.2);
}
module foot(){
    linear_extrude(5) difference(){
        hull() for(x=[-16,16]) translate([x,4]) circle(r=4);
        polygon([[-1.4,9],[1.4,9],[0.85,2],[-0.85,2]]);
    }
}
if(part=="fit") pocket();
if(part=="array"){
    for(x=[-47,47],y=[-30,30]) translate([x,y]) pocket();
    difference(){
      union(){
        for(x=[-47,47]) bar([x-7, -36.7],[x-7,23.3],3,2);
    for(y=[-36.7,23.3]) bar([-54,y],[54,y],3,2);
    bar([-54,-36.7],[40,23.3],2.8,2);
      }
      // Preserve the rear clearance for bare pads and components.
      for(x=[-47,47],y=[-30,30]) translate([x-11,y-9,1.2]) cube([22,19,4]);
    }
    for(x=[-22,22]) translate([x,47]) foot();
}
