/* Logo Landing | Minecraft Animation Skills
   Native 2D transform keys. File > Scripts > Run Script File.
   Place one still, title or precomp at its resting pose. Start at the playhead.
   Nothing is read from or saved to disk. Times below are offsets at 30 fps.
*/
(function () {
    // The final sample is the artist's resting scale, position and angle.
    var zoom = [[0,10.5],[1,12.12],[2,13.69],[3,14.96],[4,15.96],[5,16.7],
                [6,17.21],[7,17.54],[8,17.71],[10,17.77],[12,17.54],[16,16.96],
                [19,16.72],[22,16.64],[27,16.68],[35,16.74],[57,16.53],[86,16.34]];
    var drift = [[0,-9,65],[2,-7,37],[4,-4,11],[6,-1,-2],[8,0,-7],[10,0,-8],
                 [12,0,-6],[17,0,1],[22,0,3],[35,0,0],[56,0,-1],[75,0,2],[86,0,0]];
    var tilt = [[0,-5.92],[2,-3.17],[5,-0.61],[8,0.78],[10,0.91],[17,0.05],[23,-0.13],[32,0],[86,0]];
    var alpha = [[0,0.06],[1,0.34],[3,0.86],[5,1]];

    function channel(layer, name) {
        return layer.property("ADBE Transform Group").property("ADBE " + name);
    }
    function validate(comp, layer, time, spin, fade) {
        if (!(comp instanceof CompItem)) throw Error("Open a composition first.");
        if (!layer || !layer.hasVideo || layer.nullLayer || layer.adjustmentLayer || layer.guideLayer)
            throw Error("Select one image, text, shape or precomp layer.");
        if (layer.locked || layer.threeDLayer || layer.parent || !layer.enabled)
            throw Error("Use an unlocked, visible, unparented 2D layer.");
        if (time < Math.max(0, layer.inPoint) || time >= Math.min(comp.duration, layer.outPoint))
            throw Error("Move the playhead inside the layer.");
        if (channel(layer,"Position").dimensionsSeparated)
            throw Error("Position dimensions must be joined. Try a new precomp.");
        var props = ["Scale","Position"];
        if (spin) props.push("Rotate Z");
        if (fade) props.push("Opacity");
        for (var i=0; i<props.length; i++) {
            var a = channel(layer, props[i]);
            if (!a || !a.canVaryOverTime || a.numKeys || (a.canSetExpression && a.expression !== ""))
                throw Error(props[i] + " is unavailable or animated. Precompose the layer to keep its existing motion.");
        }
    }
    function apply(comp, layer, time, spin, fade, fit) {
        validate(comp,layer,time,spin,fade);
        var tail = Math.min(comp.duration,layer.outPoint) - comp.frameDuration - time;
        var span = 86/30;
        if (tail < span - 0.00001 && !fit)
            throw Error("Leave 2.9 seconds, or turn on Fit to shorten the move.");
        if (tail < 0.4 || tail < 6*comp.frameDuration)
            throw Error("Leave at least 0.4 seconds and seven visible frames.");
        var speed = Math.min(tail, span)/86;
        var s = channel(layer,"Scale").value, pos = channel(layer,"Position").value;
        var r = spin ? channel(layer,"Rotate Z").value : 0;
        var op = fade ? channel(layer,"Opacity").value : 0;
        var unit = comp.height/816;
        function put(name, arr, compute) {
            var a = channel(layer,name), times = [], values = [], i;
            for (i=0; i<arr.length; i++) {
                times.push(time + arr[i][0]*speed);
                values.push(compute(arr[i]));
            }
            a.setValuesAtTimes(times,values);
            for (i=1; i<=a.numKeys; i++) {
                a.setInterpolationTypeAtKey(i, KeyframeInterpolationType.LINEAR, KeyframeInterpolationType.LINEAR);
                if (name === "Position") {
                    a.setSpatialAutoBezierAtKey(i,false);
                    a.setSpatialContinuousAtKey(i,false);
                    var v = (a.propertyValueType===PropertyValueType.ThreeD_SPATIAL) ? [0,0,0] : [0,0];
                    a.setSpatialTangentsAtKey(i,v,v);
                }
            }
        }
        put("Scale",zoom,function(v) {
            var factor = v[1]/zoom[zoom.length-1][1];
            return [s[0]*factor,s[1]*factor];
        });
        put("Position",drift,function(v) {
            return [pos[0] + v[1]*unit/comp.pixelAspect,pos[1] + v[2]*unit];
        });
        if (spin) put("Rotate Z",tilt,function(v) {return r+v[1];});
        if (fade) {
            put("Opacity",alpha,function(v) {return op*v[1];});
            if (time > layer.inPoint + 0.0001)
                channel(layer,"Opacity").setValueAtTime(Math.max(layer.inPoint,time-comp.frameDuration),0);
        }
    }
    function patch(shape, name, points, rgb) {
        var contents = shape.property("ADBE Root Vectors Group");
        var group = contents.addProperty("ADBE Vector Group");
        group.name = name;
        if (group.propertyIndex > 1) group.moveTo(1);
        var elements = contents.property(1).property("ADBE Vectors Group");
        var path = elements.addProperty("ADBE Vector Shape - Group");
        var outline = new Shape();
        outline.vertices = points; outline.closed = true;
        path.property("ADBE Vector Shape").setValue(outline);
        var fill = elements.addProperty("ADBE Vector Graphic - Fill");
        fill.property("ADBE Vector Fill Color").setValue(rgb);
    }
    function example() {
        var p = app.project || app.newProject();
        var comp = p.items.addComp("Logo Landing | Demo",960,540,1,3.6,30);
        var bg = comp.layers.addSolid([0.046,0.063,0.127],"Ink",960,540,1,3.6);
        var icon = comp.layers.addShape();
        icon.name = "Lantern badge | Press U to edit";
        channel(icon,"Position").setValue([480,270]);
        var dark=[0.058,0.096,0.197],mint=[0.352,0.966,0.807],ice=[0.867,1,0.972];
        var teal=[0.054,0.521,0.627],blue=[0.152,0.277,0.557];
        patch(icon,"Hook", [[-36,-104],[-36,-152],[-21,-152],[-21,-166],[21,-166],[21,-152],[36,-152],[36,-104],[19,-104],[19,-145],[-19,-145],[-19,-104]],mint);
        patch(icon,"Edge", [[-84,-117],[84,-117],[84,-93],[104,-93],[104,97],[78,97],[78,120],[24,120],[24,141],[-24,141],[-24,120],[-78,120],[-78,97],[-104,97],[-104,-93],[-84,-93]],teal);
        patch(icon,"Enamel", [[-87,-77],[87,-77],[87,75],[-87,75]],dark);
        patch(icon,"Cap", [[-83,-117],[83,-117],[83,-94],[-83,-94]],mint);
        patch(icon,"Cap shine", [[-70,-117],[-19,-117],[-19,-108],[-70,-108]],ice);
        patch(icon,"Bottom", [[-104,76],[104,76],[104,96],[-104,96]],blue);
        patch(icon,"Honey", [[-70,-62],[70,-62],[70,59],[-70,59]],[1,0.553,0.108]);
        patch(icon,"Glow", [[-50,-44],[50,-44],[50,46],[-50,46]],[1,0.797,0.199]);
        patch(icon,"Shine", [[-9,-44],[9,-44],[9,-18],[21,-18],[21,-9],[45,-9],[45,9],[21,9],[21,18],[9,18],[9,44],[-9,44],[-9,18],[-21,18],[-21,9],[-45,9],[-45,-9],[-21,-9],[-21,-18],[-9,-18]],[1,1,0.832]);
        for (var side=-1; side<=1; side+=2) {
            var x=side*156,y=side*32;
            patch(icon,"Spark",[[x-6,y-25],[x+6,y-25],[x+6,y-6],[x+23,y-6],[x+23,y+6],[x+6,y+6],[x+6,y+25],[x-6,y+25],[x-6,y+6],[x-23,y+6],[x-23,y-6],[x-6,y-6]],mint);
        }
        apply(comp,icon,0,true,true,false);
        comp.markerProperty.setValueAtTime(0,new MarkerValue("Entrance"));
        comp.markerProperty.setValueAtTime(10/30,new MarkerValue("Peak"));
        comp.markerProperty.setValueAtTime(86/30,new MarkerValue("Rest"));
        comp.openInViewer(); comp.time=10/30;
        bg.selected=false; icon.selected=true;
        return comp;
    }
    function run() {
        var c=app.project ? app.project.activeItem : null;
        var selected=(c instanceof CompItem) && c.selectedLayers.length===1 ? c.selectedLayers[0] : null;
        var w=new Window("dialog","Logo Landing");
        w.alignChildren="left";
        w.add("statictext",undefined,"Set the resting pose first. Start the move at the playhead.");
        var turn=w.add("checkbox",undefined,"Tilt and settle");turn.value=true;
        var fade=w.add("checkbox",undefined,"Fade in and hide earlier frames");fade.value=true;
        var fit=w.add("checkbox",undefined,"Fit the move if less than 2.9 seconds remain");fit.value=true;
        var buttons=w.add("group"); buttons.alignment="right";
        var demo=buttons.add("button",undefined,"Demo");
        demo.onClick=function(){w.close(3);};
        buttons.add("button",undefined,"Cancel",{name:"cancel"});
        var go=buttons.add("button",undefined,"Apply",{name:"ok"});
        go.enabled=!!selected;
        if (!selected) w.add("statictext",undefined,"To apply, select one 2D layer and run again.");
        var result=w.show();
        if (result!==1 && result!==3) return;
        app.beginUndoGroup("Logo Landing");
        try {
            if (result===3) example();
            else apply(c,selected,c.time,turn.value,fade.value,fit.value);
        } catch (e) {alert("Logo Landing: " + e.toString());}
        finally {app.endUndoGroup();}
    }
    run();
}());
