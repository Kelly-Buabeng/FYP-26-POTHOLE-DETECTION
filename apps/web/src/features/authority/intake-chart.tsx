"use client";
import { useEffect, useRef } from "react";
import { init, use as registerCharts } from "echarts/core";
import { GridComponent, TooltipComponent } from "echarts/components";
import { LineChart } from "echarts/charts";
import { SVGRenderer } from "echarts/renderers";
registerCharts([LineChart, GridComponent, TooltipComponent, SVGRenderer]);
export default function IntakeChart({
  values,
}: {
  values: { day: string; reports: number | null; issues: number }[];
}) {
  const ref = useRef<HTMLDivElement>(null);
  useEffect(() => {
    const el = ref.current!;
    const chart = init(el, undefined, { renderer: "svg" });
    function draw() {
      const styles = getComputedStyle(el),
        token = (name: string) => styles.getPropertyValue("--" + name).trim();
      const labels = { color: token("muted"), fontFamily: styles.fontFamily, fontSize: 12 };
      chart.setOption(
        {
          animation: false,
          tooltip: { trigger: "axis", confine: true, renderMode: "richText" },
          grid: { left: 32, right: 22, top: 18, bottom: 32 },
          xAxis: {
            type: "category",
            boundaryGap: false,
            data: values.map((v) => v.day.slice(5).replace("-", "/")),
            axisLabel: labels,
            axisTick: { show: false },
            axisLine: { lineStyle: { color: token("edge") } },
          },
          yAxis: {
            type: "value",
            minInterval: 1,
            axisLabel: labels,
            splitLine: { lineStyle: { color: token("rule") } },
          },
          series: ["Accepted reports", "New incidents"].map((name, i) => ({
            name,
            type: "line",
            symbol: "emptyCircle",
            symbolSize: values.length > 31 ? 2 : 7,
            color: token(i ? "series-b" : "series-a"),
            lineStyle: { type: i ? "dashed" : "solid", width: 2.5 },
            data: values.map((v) => (i ? v.issues : v.reports)),
          })),
        },
        true,
      );
    }
    const resize = new ResizeObserver(() => chart.resize()),
      theme = new MutationObserver(draw);
    resize.observe(el);
    theme.observe(document.documentElement, { attributes: true });
    draw();
    return () => {
      resize.disconnect();
      theme.disconnect();
      chart.dispose();
    };
  }, [values]);
  return <div className="au-chart" aria-hidden ref={ref} />;
}
