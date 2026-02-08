import { LineChart, Line, ResponsiveContainer } from 'recharts';

interface SparklineProps {
  data: number[];
  width?: number;
  height?: number;
  color?: string;
}

export function Sparkline({ 
  data, 
  width = 80, 
  height = 24,
  color 
}: SparklineProps) {
  const isPositive = data[data.length - 1] >= data[0];
  const strokeColor = color || (isPositive ? '#2F8E92' : '#D14E5A');
  
  const chartData = data.map((value, index) => ({ index, value }));
  
  return (
    <ResponsiveContainer width={width} height={height}>
      <LineChart data={chartData}>
        <Line
          type="monotone"
          dataKey="value"
          stroke={strokeColor}
          strokeWidth={1.5}
          dot={false}
        />
      </LineChart>
    </ResponsiveContainer>
  );
}
