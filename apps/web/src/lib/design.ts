// Resolve at draw time, including after an appearance change.
export function visualPalette(element: Element) {
  const css = getComputedStyle(element);
  const read = (key: string) => css.getPropertyValue("--" + key).trim();
  return {
    color: ["a", "b", "c", "d", "e"].map((key) => read("series-" + key)),
    textStyle: { color: read("text"), fontFamily: css.fontFamily },
    axis: read("muted"),
    gridLine: read("rule"),
    surface: read("surface"),
    sequential: read("seq")
      .split(",")
      .map((x) => x.trim()),
    map: {
      land: read("land"),
      water: read("water"),
      road: read("road"),
      park: read("park"),
      boundary: read("boundary"),
      label: read("map-label"),
      asset: read("asset"),
      heat: read("heat")
        .split(",")
        .map((x) => x.trim()),
    },
  };
}
