const fs = require("node:fs");
const path = require("node:path");

const bundlePath = require.resolve("html2pdf.js");
const bundleDirectory = path.dirname(bundlePath);
const source = fs.readFileSync(bundlePath, "utf8");
const missingSourceMaps = new Set();

const preparedSource = source.replace(
  /\/\/[#@]\s*sourceMappingURL=([^\s]+)/g,
  (directive, sourceMapUrl) => {
    if (
      sourceMapUrl.startsWith("data:") ||
      /^[a-z][a-z\d+.-]*:/i.test(sourceMapUrl) ||
      path.isAbsolute(sourceMapUrl)
    ) {
      return directive;
    }

    if (fs.existsSync(path.resolve(bundleDirectory, sourceMapUrl))) {
      return directive;
    }

    missingSourceMaps.add(sourceMapUrl);
    return "";
  }
);

if (preparedSource !== source) {
  fs.writeFileSync(bundlePath, preparedSource);
  console.log(
    `Removed ${missingSourceMaps.size} reference(s) to missing html2pdf.js source maps.`
  );
}
