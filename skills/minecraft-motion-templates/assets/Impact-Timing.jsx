/* Impact Timing | Run in After Effects with File > Scripts > Run Script File.
   Adds a self-contained reference composition. Position keys follow a real
   deflection study. Disable the guide to use the transparent light pass.
   Original shot frame 265 = local frame 17 = time 16/30 seconds. */
(function () {
    var fps=30, width=2560, height=1080, duration=31/fps;
    // Source frame, blade x/y, bolt x/y, hilt x/y.
    var points=[
        [249,1408.43,793.56,-1278.71,474.86,1972.95,759.43],
        [250,1361.22,729.84,-1159.56,470.18,1950.45,739.68],
        [251,1305.53,653.06,-1050.32,466.72,1915.87,713.66],
        [252,1253.77,587.15,-944.67,465.12,1880.91,691.14],
        [253,1226.78,574.24,-836.46,465.09,1866.74,691.26],
        [254,1259.77,691.31,-719.5,466.99,1893.48,761.48],
        [255,1272.61,817.35,-582.96,471.95,1910.34,846.57],
        [256,1226.62,862.94,-422.44,477.88,1902.88,917.99],
        [257,1178.56,861.88,-248.64,485.25,1893.17,980.17],
        [258,1135.04,850.54,-71.04,495.02,1882.96,1045.96],
        [259,1100.54,838.92,109,507.25,1875.44,1119.91],
        [260,1082.01,811.1,289.36,521.75,1875.34,1192.83],
        [261,1083.71,760.23,467.1,538.04,1882.11,1246.66],
        [262,1094.37,710.78,638.43,555.35,1889.48,1291.6],
        [263,1108.98,667.21,804.36,570.58,1895.85,1325.65],
        [264,1121.63,622.75,967.88,581.7,1892.73,1347.46],
        [265,1132.22,667.12,1132.22,667.12,1892.39,1445.7],
        [266,1078.21,578.05,1067.3,590.77,1801.56,1394.88],
        [267,1060.02,515.21,1034.07,528.47,1779,1341.61],
        [268,1057.65,541.95,1012.67,549.69,1790.68,1367.81],
        [269,1045.39,571.44,977.28,572.34,1784.3,1397.37],
        [270,1025.95,535.94,912.82,536.68,1741.67,1370.04],
        [271,1019.52,466.54,828.66,479.32,1676.2,1320.27],
        [272,1032.2,393.95,740.16,443.97,1607.11,1260.23],
        [273,1023.96,347.34,656.1,421.06,1521.83,1206.34],
        [274,983.36,326.71,579.2,386.17,1427.94,1164.18],
        [275,931.72,295.41,504.3,340.88,1334.85,1105.1],
        [276,888.46,275.96,423.38,298.93,1260.07,1057.94],
        [277,856.98,272.88,333.35,262.69,1200.45,1024.88],
        [278,837.46,277.24,242.56,226.5,1153.42,994.39],
        [279,823,281.33,157.74,189.68,1113.7,961.58]
    ];
    function sec(f){return (f-249)/fps;}
    function tr(layer,k){return layer.property("ADBE Transform Group").property("ADBE "+k);}
    function key(prop,f,v){prop.setValueAtTime(sec(f),v);}
    function track(prop,keys){
        for(var j=0;j<keys.length;j++){key(prop,keys[j][0],keys[j][1]);}
    }
    function cue(c,f,name){
        c.markerProperty.setValueAtTime(sec(f),new MarkerValue(name));
    }
    function rect(c,name,wh,color,r){
        var l=c.layers.addShape();
        l.name=name;
        var root=l.property("ADBE Root Vectors Group");
        var box=root.addProperty("ADBE Vector Shape - Rect");
        box.property("ADBE Vector Rect Size").setValue(wh);
        box.property("ADBE Vector Rect Roundness").setValue(r||0);
        var fill=root.addProperty("ADBE Vector Graphic - Fill");
        fill.property("ADBE Vector Fill Color").setValue(color);
        tr(l,"Position").setValue([0,0]);
        return l;
    }
    function child(c,name,w,h,color,ref,xy,angle){
        var l=rect(c,name,[w,h],color,Math.min(h/2,3));
        l.setParentWithJump(ref);
        tr(l,"Position").setValue(xy);
        tr(l,"Rotate Z").setValue(angle);
        return l;
    }
    function path(c,name,n){
        var ob=c.layers.addNull(duration);
        ob.name=name;
        ob.source.parentFolder=c.parentFolder;
        tr(ob,"Anchor Point").setValue([0,0]);
        var pos=tr(ob,"Position");
        for(var j=0;j<points.length;j++) {
            var p=points[j];
            key(pos,p[0],[p[n],p[n+1]]);
            pos.setSpatialAutoBezierAtKey(j+1,false);
            pos.setSpatialContinuousAtKey(j+1,false);
            var zero = pos.value.length===3 ? [0,0,0] : [0,0];
            try {pos.setSpatialTangentsAtKey(j+1,zero,zero);}
            catch(tangents){pos.setSpatialTangentsAtKey(j+1,[0,0,0],[0,0,0]);}
        }
        return ob;
    }
    function blur(l,px){
        var e=l.property("ADBE Effect Parade").addProperty("ADBE Gaussian Blur 2");
        e.property(1).setValue(px);
    }
    function study(p,folder){
        var g=p.items.addComp("02   Timing diagram",width,height,1,duration,fps);
        g.parentFolder=folder;
        var bg=rect(g,"Board",[width,height],[.028,.067,.107]);
        tr(bg,"Position").setValue([width/2,height/2]);
        var a=path(g,"Blade pivot",1);
        var dir=tr(a,"Rotate Z");
        for(var i=0;i<points.length;i++){
            var r=points[i];
            key(dir,r[0],Math.atan2(r[6]-r[2],r[5]-r[1])*180/Math.PI);
        }
        child(g,"Blade",1960,225,[.015,.302,.383],a,[-30,112],0);
        child(g,"Edge",1940,18,[.25,.935,.84],a,[-31,8],0);
        child(g,"Spine",1930,52,[.1,.54,.59],a,[-31,102],0);
        var bolt=path(g,"Bolt tip",3);
        child(g,"Shaft",1920,43,[.635,.27,.101],bolt,[-1055,0],0);
        child(g,"Collar",55,71,[.993,.746,.26],bolt,[-158,0],0);
        child(g,"Point",115,115,[1,.503,.083],bolt,[-81,0],45);
        child(g,"Centre",55,55,[1,.897,.57],bolt,[-42,0],45);
        track(tr(bolt,"Rotate Z"),[[249,9],[264,1],[265,0],[269,1],[274,-13],[279,-29]]);
        return g;
    }
    function build(){
        var p=app.project||app.newProject();
        var dir=p.items.addFolder("Motion studies  /  Deflection");
        var c=p.items.addComp("01   IMPACT   /   Deflection",width,height,1,duration,fps);
        c.parentFolder=dir;
        var guide=c.layers.add(study(p,dir));
        guide.name="DIAGRAM   /   Turn off for alpha";
        guide.label=8;
        var pivot=path(c,"CONTACT   /   Paste your track here",1);
        pivot.label=11;
        function lamp(name,w,h,color,angle,soft,keys){
            var l=child(c,name,w,h,color,pivot,[0,0],angle);
            if(soft>0){blur(l,soft);}
            l.blendingMode=BlendingMode.ADD;
            track(tr(l,"Opacity"),keys);
            l.inPoint=sec(keys[0][0]);
            l.outPoint=sec(keys[keys.length-1][0]+1);
            l.label=9;
            return l;
        }
        var air=lamp("01   Reflected light",546,412,[.11,.73,1],-28,223,
            [[264,0],[265,14],[266,46],[269,21],[272,9],[276,0]]);
        var spark=lamp("02   Hot centre",261,146,[1,.512,.146],-21,82,
            [[264,0],[265,73],[266,98],[267,41],[269,9],[272,0]]);
        var blade=lamp("03   Edge",742,12,[1,.842,.527],-10.3,17,
            [[264,0],[265,44],[266,71],[267,23],[269,4],[272,0]]);
        track(tr(blade,"Scale"),[[264,[35,61]],[266,[171,119]],[270,[96,76]]]);
        var angle=[-172,149,118,-159,177,153,212,250,197];
        for(var k=0;k<angle.length;k++){
            var start=265+(k%3),stop=start+4+(k%4);
            var tint=(k%2)?[1,.618,.173]:[1,.884,.626];
            var dot=lamp("Debris "+(k+1),71+k*7,6-(k%3),tint,angle[k],1.5,
                [[start,0],[start+1,92],[stop-1,39],[stop,0]]);
            var theta=angle[k]*Math.PI/180;
            var d=267+43*k;
            track(tr(dot,"Position"),[[start,[0,0]],[start+2,[.63*d*Math.cos(theta),.63*d*Math.sin(theta)]],
                                      [stop,[d*Math.cos(theta),d*Math.sin(theta)+40]]]);
            track(tr(dot,"Scale"),[[start,[1,21]],[start+1,[117,101]],[stop,[9,19]]]);
        }
        cue(c,249,"Approach");
        cue(c,265,"Contact  /  source 265");
        cue(c,266,"Peak light");
        cue(c,269,"Separation");
        c.comment="31 frames at 30 fps. Align the contact marker, replace the null position keys and disable the diagram.";
        c.time=sec(266);
        c.openInViewer();
    }
    app.beginUndoGroup("Build deflection exercise");
    try {build();}
    finally {app.endUndoGroup();}
})();