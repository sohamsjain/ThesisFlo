/**
 * ThesisFlo — Minimal Canvas Price Chart
 * Draws a simple line chart for thesis performance tracking.
 */

function drawPriceChart(canvasId, data, entryPrice) {
    var canvas = document.getElementById(canvasId);
    if (!canvas || !data || data.length === 0) return;

    var ctx = canvas.getContext('2d');
    var dpr = window.devicePixelRatio || 1;

    // Size canvas properly
    var rect = canvas.parentElement.getBoundingClientRect();
    var width = rect.width - 48; // account for container padding
    var height = 240;
    canvas.width = width * dpr;
    canvas.height = height * dpr;
    canvas.style.width = width + 'px';
    canvas.style.height = height + 'px';
    ctx.scale(dpr, dpr);

    // Chart margins
    var margin = { top: 20, right: 20, bottom: 40, left: 60 };
    var chartW = width - margin.left - margin.right;
    var chartH = height - margin.top - margin.bottom;

    // Extract prices and compute bounds
    var prices = data.map(function(d) { return d.price; });
    var allValues = prices.concat([entryPrice]);
    var minP = Math.min.apply(null, allValues);
    var maxP = Math.max.apply(null, allValues);
    var padding = (maxP - minP) * 0.1 || 1;
    minP -= padding;
    maxP += padding;

    // Scale functions
    function scaleX(i) {
        if (data.length === 1) return margin.left + chartW / 2;
        return margin.left + (i / (data.length - 1)) * chartW;
    }
    function scaleY(p) {
        return margin.top + chartH - ((p - minP) / (maxP - minP)) * chartH;
    }

    // Colors
    var lineColor = '#1a1a1a';
    var entryColor = '#999';
    var gridColor = '#e8e6e1';
    var textColor = '#6b6b6b';
    var dotColor = '#2c2c2c';

    // Clear
    ctx.clearRect(0, 0, width, height);

    // Y-axis grid lines
    ctx.font = '11px -apple-system, Helvetica, Arial, sans-serif';
    ctx.textAlign = 'right';
    ctx.textBaseline = 'middle';
    var yTicks = 5;
    for (var i = 0; i <= yTicks; i++) {
        var val = minP + (maxP - minP) * (i / yTicks);
        var y = scaleY(val);
        ctx.strokeStyle = gridColor;
        ctx.lineWidth = 0.5;
        ctx.beginPath();
        ctx.moveTo(margin.left, y);
        ctx.lineTo(margin.left + chartW, y);
        ctx.stroke();

        ctx.fillStyle = textColor;
        ctx.fillText('$' + val.toFixed(0), margin.left - 8, y);
    }

    // Entry price reference line
    var entryY = scaleY(entryPrice);
    ctx.strokeStyle = entryColor;
    ctx.lineWidth = 1;
    ctx.setLineDash([4, 4]);
    ctx.beginPath();
    ctx.moveTo(margin.left, entryY);
    ctx.lineTo(margin.left + chartW, entryY);
    ctx.stroke();
    ctx.setLineDash([]);

    ctx.fillStyle = entryColor;
    ctx.textAlign = 'left';
    ctx.fillText('Entry $' + entryPrice.toFixed(2), margin.left + 4, entryY - 8);

    // Price line
    ctx.strokeStyle = lineColor;
    ctx.lineWidth = 1.5;
    ctx.lineJoin = 'round';
    ctx.beginPath();
    for (var j = 0; j < data.length; j++) {
        var x = scaleX(j);
        var py = scaleY(data[j].price);
        if (j === 0) ctx.moveTo(x, py);
        else ctx.lineTo(x, py);
    }
    ctx.stroke();

    // Dots at each data point
    for (var k = 0; k < data.length; k++) {
        ctx.fillStyle = dotColor;
        ctx.beginPath();
        ctx.arc(scaleX(k), scaleY(data[k].price), 2.5, 0, Math.PI * 2);
        ctx.fill();
    }

    // X-axis date labels (show first, middle, last)
    ctx.fillStyle = textColor;
    ctx.textAlign = 'center';
    ctx.textBaseline = 'top';
    var labelIndices = [0];
    if (data.length > 2) labelIndices.push(Math.floor(data.length / 2));
    if (data.length > 1) labelIndices.push(data.length - 1);

    for (var m = 0; m < labelIndices.length; m++) {
        var idx = labelIndices[m];
        ctx.fillText(data[idx].date, scaleX(idx), margin.top + chartH + 12);
    }
}
