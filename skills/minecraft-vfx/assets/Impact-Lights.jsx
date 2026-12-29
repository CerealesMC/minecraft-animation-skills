/* Impact Lights | Minecraft Animation Skills
   Run from File > Scripts > Run Script File. Native layers, no plug-ins or disk access.
   Source timing: La fugueuse, 2160 x 1000, 30 fps. Frame 1 starts at zero.
*/
(function () {
    var contact = [[22,0],[23,15.4],[24,10.1],[26,3.3],[30,0]];
    var rebound = [[134,0],[135,11.2],[137,3.1],[140,0],[144,0],[145,4],[147,0]];
    var aura = [[1,6.2],[18,6.4],[23,12],[29,8.1],[46,11],[73,9.1],[110,11.5],
                [121,10.5],[132,7.2],[135,10.1],[146,7],[156,6.2],[181,6.2]];
    var edge = [[1,14],[22,12],[44,14],[93,16.6],[113,17],[138,13],[181,14]];
    var diffusion = [[1,.046],[19,.044],[23,.102],[29,.067],[46,.063],[81,.044],
                     [108,.058],[120,.067],[132,.041],[135,.076],[143,.046],[181,.046]];
    var exposure = [[1,.011],[17,.019],[21,-.018],[23,.081],[25,.028],[31,-.033],
                    [46,.008],[83,.014],[109,.023],[120,.013],[132,-.016],
                    [135,.033],[157,.013],[181,.011]];
    // Projected screen coordinates and scale, including one matching return key.
    var path = [
        [1244.23,691.32,89.59],[1248.66,698.13,89.74],[1254.14,705.22,89.97],[1260.55,712.48,90.27],
        [1267.73,719.76,90.64],[1275.54,726.95,91.05],[1283.81,733.9,91.5],[1292.39,740.48,91.98],
        [1301.09,746.57,92.47],[1309.74,752.01,92.96],[1318.13,756.67,93.44],[1326.07,760.4,93.9],
        [1333.36,763.24,94.32],[1340.77,765.91,94.73],[1347.8,772.47,94.95],[1352.96,784.17,94.97],
        [1356.31,797.46,95.29],[1357.48,808.7,96.39],[1355.5,813.84,98.64],[1350.26,808.74,101.88],
        [1340.83,783.84,105.55],[1329.49,742.92,109.91],[1318.19,700.79,114.83],[1295.23,760.26,119.26],
        [1302.67,736.69,121.2],[1278.6,733.46,121.11],[1281.79,740.38,120.92],[1260.93,721.22,120.69],
        [1258.58,707.18,120.31],[1253.61,698.72,119.92],[1256.69,681.34,119.21],[1277.32,656.89,117.99],
        [1299.24,625.81,116.44],[1324.11,578.12,114.7],[1344.58,525.85,112.88],[1364.84,477.08,111.08],
        [1381.84,432,109.38],[1395.37,392.98,107.83],[1411.17,359.31,106.44],[1432.62,326.93,105.18],
        [1455.4,298.07,104.05],[1475.27,274.88,102.98],[1488.49,258.36,102],[1491.42,249.46,101.14],
        [1488.09,246.45,100.38],[1484.79,246.53,99.7],[1479.16,248.98,99.09],[1469.52,253.15,98.54],
        [1456.82,258.5,98.04],[1441.94,264.48,97.6],[1427.63,270.61,97.23],[1416.23,276.37,96.94],
        [1408.03,281.22,96.73],[1402.88,287.37,96.61],[1400.97,296.55,96.59],[1403.22,308.46,96.69],
        [1408.04,323.02,96.9],[1413.13,339.32,97.22],[1418.41,356.51,97.64],[1423.73,373.67,98.12],
        [1428.96,389.82,98.67],[1433.98,403.95,99.28],[1438.64,414.98,99.94],[1442.75,421.83,100.64],
        [1446.12,423.41,101.35],[1450.23,421.8,102.11],[1456.45,419.86,102.94],[1464.32,417.53,103.83],
        [1473.37,414.79,104.75],[1483.1,411.59,105.69],[1492.99,407.91,106.62],[1502.49,403.7,107.52],
        [1511.02,398.95,108.37],[1519.27,393.35,109.19],[1528.16,386.81,110.02],[1537.47,379.62,110.85],
        [1546.95,372.05,111.7],[1556.35,364.41,112.55],[1565.43,356.99,113.41],[1573.95,350.18,114.29],
        [1581.64,344.35,115.15],[1588.24,339.86,116.02],[1593.49,337.08,116.88],[1597.11,336.39,117.74],
        [1599.04,337.45,118.58],[1599.62,339.53,119.42],[1599.13,342.43,120.28],[1597.72,345.98,121.15],
        [1595.52,350,122.04],[1592.68,354.32,122.92],[1589.35,358.75,123.78],[1585.67,363.09,124.63],
        [1581.79,367.14,125.43],[1577.79,370.68,126.19],[1573.75,373.63,126.92],[1569.27,376.57,127.63],
        [1563.87,380,128.32],[1557.73,383.82,129.01],[1551,387.92,129.67],[1543.83,392.2,130.31],
        [1536.41,396.53,130.91],[1528.89,400.81,131.47],[1521.46,404.9,131.99],[1514.28,408.67,132.45],
        [1507.53,411.99,132.85],[1501.39,414.72,133.19],[1496.11,416.79,133.46],[1491.88,418.08,133.67],
        [1488.68,421.27,133.79],[1487.12,425.85,133.78],[1488.28,426.6,133.66],[1493.2,417.93,133.44],
        [1503.45,401.72,133.3],[1518.28,383.44,133.2],[1534.19,363.26,132.63],[1547.68,341.6,131.2],
        [1556.14,318.85,128.85],[1557.88,299.01,125.66],[1550.42,287.4,122.04],[1532.4,286.12,118.39],
        [1507.46,287.71,115.03],[1479.07,287.54,112.25],[1447.58,292.11,110.07],[1413.1,307.82,108.49],
        [1376.93,332.5,107.62],[1340.78,355.18,107.25],[1305.21,371.93,106.91],[1271.08,384.17,106.42],
        [1239.75,393.64,105.75],[1212.54,402.05,104.89],[1190.67,410.94,103.87],[1175.57,429.36,102.7],
        [1164.23,463.13,101.4],[1152.23,509.2,100.15],[1140.21,600.24,99.14],[1142.11,605.17,97.95],
        [1140.88,586.25,97.11],[1135.64,554.33,96.55],[1130.15,524.18,96.06],[1128.16,511.21,95.53],
        [1131.32,517.03,94.91],[1137.62,530.05,94.27],[1145.06,546.76,93.68],[1151.54,564.19,93.19],
        [1155.2,578.81,92.82],[1157.02,583.76,92.57],[1159.22,574.8,92.38],[1161.57,566.2,92.24],
        [1163.77,574.2,92.15],[1166.08,582.41,92.13],[1168.56,583.8,92.14],[1171.04,585.25,92.2],
        [1173.46,586.68,92.27],[1175.8,588,92.35],[1178.03,589.13,92.42],[1180.11,589.98,92.48],
        [1181.97,590.54,92.52],[1183.64,591.14,92.57],[1184.92,591.68,92.66],[1185.64,591.85,92.8],
        [1185.87,591.78,92.96],[1185.69,591.64,93.12],[1185.32,591.55,93.27],[1185.02,591.67,93.4],
        [1184.92,592.14,93.5],[1185.15,593.1,93.54],[1185.81,594.69,93.52],[1187.08,597.21,93.44],
        [1189.12,601,93.32],[1192.03,606.19,93.13],[1195.71,612.61,92.85],[1200.02,619.98,92.5],
        [1204.8,628.05,92.1],[1209.93,636.57,91.68],[1215.25,645.31,91.26],[1220.64,654.04,90.84],
        [1225.96,662.56,90.46],[1231.06,670.51,90.1],[1235.8,677.81,89.79],[1240.2,684.67,89.59],
        [1244.23,691.32,89.59]
    ];

    function transform(layer, name) {
        return layer.property("ADBE Transform Group").property("ADBE " + name);
    }
    function apply(prop, pairs, cue, offset, gain) {
        for (var k = 0; k < pairs.length; k++) {
            prop.setValueAtTime(offset + (pairs[k][0] - cue) / 30, pairs[k][1] * gain);
        }
    }
    function ellipse(c, name, rgb, center, radiusX, radiusY, blur, inverted) {
        var width = Math.ceil(Math.max(radiusX + blur * 2, c.width / 2) * 2);
        var height = Math.ceil(Math.max(radiusY + blur * 2, c.height / 2) * 2);
        var l = c.layers.addSolid(rgb, name, Math.min(30000,width),
                                   Math.min(30000,height), c.pixelAspect, c.duration);
        var mask = l.property("ADBE Mask Parade").addProperty("ADBE Mask Atom");
        var shape = new Shape(), x = l.width/2, y = l.height/2;
        var a = radiusX * .55228475, b = radiusY * .55228475;
        shape.vertices = [[x+radiusX,y],[x,y+radiusY],[x-radiusX,y],[x,y-radiusY]];
        shape.inTangents = [[0,-b],[a,0],[0,b],[-a,0]];
        shape.outTangents = [[0,b],[-a,0],[0,-b],[a,0]];
        shape.closed = true;
        mask.property("ADBE Mask Shape").setValue(shape);
        mask.inverted = inverted;
        mask.property("ADBE Mask Feather").setValue([blur,blur]);
        l.blendingMode = inverted ? BlendingMode.NORMAL : BlendingMode.ADD;
        l.label = inverted ? 12 : 8;
        transform(l,"Position").setValue(center);
        return l;
    }
    function track(l, c, t, center, absolute, scale) {
        var mult = Math.min(c.width/2160, c.height/1000);
        var p = transform(l, "Position"), z = transform(l, "Scale");
        for (var i=0; i<path.length; i++) {
            var key = path[i];
            var x = absolute ? key[0] : center[0] + (key[0]-path[0][0])*mult;
            var y = absolute ? key[1] : center[1] + (key[1]-path[0][1])*mult;
            p.setValueAtTime(t+i/30,[x,y]);
            if (scale) z.setValueAtTime(t+i/30,[key[2],key[2]]);
        }
    }
    function make(c, kind, time, point, gain, demo) {
        var s = Math.min(c.width/2160,c.height/1000), l;
        var i, warm = kind === 0;
        if (kind < 2) {
            var keys = warm ? contact : rebound, center = warm ? 23 : 135;
            l = ellipse(c, warm ? "01  Brass | Contact" : "02  Ice | Double bounce",
                warm ? [.9,.59,.32] : [.129,.692,1], point, s*(warm?431:257),
                s*(warm?83:67), s*(warm?171:98), false);
            apply(transform(l,"Opacity"), keys, center, time, gain);
            l.inPoint = Math.max(0,time-1/30);
            l.outPoint = Math.min(c.duration,time+(warm?8:13)/30);
            if (demo) track(l,c,0,point,true,false);
        } else {
            if (kind === 2) {
                l = ellipse(c,"03  Crystal | Tracked light",[.063,.662,.995],point,
                            s*172,s*154,s*277,false);
                track(l,c,time,point,demo,true);
                apply(transform(l,"Opacity"),aura,1,time,gain);
            } else if (kind === 3) {
                l = ellipse(c,"04  Indigo | Breathing edges",[.014,.021,.056],
                    [c.width/2,c.height/2],967*c.width/2160,511*c.height/1000,s*532,true);
                apply(transform(l,"Opacity"),edge,1,time,gain);
            } else {
                l = c.layers.addSolid([1,1,1],"05  Finish | Bloom + exposure",
                                    c.width,c.height,c.pixelAspect,c.duration);
                l.adjustmentLayer = true;
                var fx = l.property("ADBE Effect Parade");
                var g = fx.addProperty("ADBE Glo2");
                g.property(2).setValue(211);
                g.property(3).setValue(32*s);
                apply(g.property(4),diffusion,1,time,gain);
                var e = fx.addProperty("ADBE Exposure2");
                apply(e.property(3),exposure,1,time,gain);
            }
            l.inPoint = time;
            l.outPoint = Math.min(c.duration,time+6);
        }
        return l;
    }
    function example() {
        var c = app.project.items.addComp("Impact Lights | 6 second study",2160,1000,1,6,30);
        var bg = c.layers.addSolid([.047,.082,.14],"Study backdrop",2160,1000,1,6);
        var tile = c.layers.addSolid([.35,.93,1],"Guide | Cube center",100,100,1,6);
        var center = [1080,500];
        track(tile,c,0,center,true,true);
        make(c,4,0,center,1,true);
        make(c,2,0,center,1,true);
        make(c,0,22/30,center,1,true);
        make(c,1,134/30,center,1,true);
        make(c,3,0,center,1,true);
        var cues = [[1,"Start"],[23,"Strike"],[111,"Catch"],[135,"Return"],[145,"Bounce"]];
        for (var j=0; j<cues.length; j++)
            c.markerProperty.setValueAtTime((cues[j][0]-1)/30,new MarkerValue(cues[j][1]));
        c.time = 22/30;
        c.openInViewer();
        return c;
    }
    function run() {
        var c = app.project && app.project.activeItem;
        var active = c instanceof CompItem;
        var w = new Window("dialog", "Impact Lights");
        w.orientation="column"; w.alignChildren="fill";
        var choice = w.add("dropdownlist",undefined,[
            "Brass  /  Contact at playhead", "Ice  /  Double bounce at playhead",
            "Crystal  /  Six-second light path", "Indigo  /  Breathing edges",
            "Finish  /  Bloom and exposure", "Demo  /  Build a six-second study"
        ]);
        choice.selection = active ? 0 : 5;
        var g = w.add("group");
        g.add("statictext",undefined,"Strength (%)");
        var amount = g.add("edittext",undefined,"100"); amount.characters=5;
        var pin = w.add("checkbox",undefined,"Start at the selected flat layer's anchor");
        var sel = active && c.selectedLayers.length === 1 ? c.selectedLayers[0] : null;
        var point = active ? [c.width/2,c.height/2] : [0,0];
        pin.enabled = false;
        if (sel && sel instanceof AVLayer && !sel.parent && !sel.threeDLayer) {
            var pos = transform(sel,"Position").valueAtTime(c.time,false);
            if (pos && isFinite(pos[0]) && isFinite(pos[1])) {
                pin.enabled=true; pin.value=true;
            }
        }
        var note = w.add("statictext",undefined,"Center by default. Move new layers with P.");
        function sync() {
            g.enabled = choice.selection.index !== 5;
            pin.enabled = !!pos && choice.selection.index < 3;
        }
        choice.onChange = sync; sync();
        var buttons = w.add("group"); buttons.alignment = "right";
        buttons.add("button",undefined,"Cancel",{name:"cancel"});
        buttons.add("button",undefined,"Create",{name:"ok"});
        if (w.show() !== 1) return;
        var k = choice.selection.index, v = Number(amount.text);
        if (k !== 5) {
            if (!active || c.time < 0 || c.time >= c.duration)
                return alert("Open a composition and place the playhead on a visible frame.");
            if (!isFinite(v) || v <= 0 || v > 400) return alert("Choose a strength above 0 and up to 400.");
            if (pin.enabled && pin.value) point = [pos[0],pos[1]];
        }
        app.beginUndoGroup("Impact Lights");
        try {
            if (k===5) example();
            else make(c,k,c.time,point,v/100,false);
        } catch (err) {
            alert("Impact Lights: " + err.toString() + ". Undo to revert the group.");
        } finally { app.endUndoGroup(); }
    }
    run();
}());
