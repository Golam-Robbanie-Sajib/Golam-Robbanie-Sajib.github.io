/* unpacks a sheet away from the page, so scrolling never waits for it */
onmessage = function (e) {
  var m = e.data, o = { premultiplyAlpha: 'none', colorSpaceConversion: 'none' };
  createImageBitmap(m.blob, o).then(function (sheet) {
    return m.cuts.reduce(function (p, c) {
      return p.then(function () { return createImageBitmap(sheet, c[1], c[2], c[3], c[4], o); }).then(function (b) { postMessage({ id: m.id, name: c[0], bmp: b }, [b]); });
    }, Promise.resolve()).then(function () { sheet.close(); postMessage({ id: m.id, done: 1 }); });
  }).catch(function (x) { postMessage({ id: m.id, fail: String(x) }); });
};
