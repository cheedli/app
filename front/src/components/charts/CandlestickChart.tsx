import {
  ComposedChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  Area,
} from 'recharts';
import type { CandlestickData } from '@/types';

interface CandlestickChartProps {
  data: CandlestickData[];
  height?: number;
  showVolume?: boolean;
  forecastData?: { date: string; value: number; upper: number; lower: number }[];
}

interface CustomCandleProps {
  x?: number;
  y?: number;
  width?: number;
  height?: number;
  payload?: CandlestickData;
}

const CustomCandle: React.FC<CustomCandleProps> = (props) => {
  const { x = 0, y = 0, width = 0, payload } = props;
  
  if (!payload) return null;
  
  const { open, high, low, close } = payload;
  const isUp = close >= open;
  const color = isUp ? '#2F8E92' : '#D14E5A';
  
  const candleWidth = Math.max(width * 0.6, 4);
  
  // Calculate positions (simplified for demo)
  const range = high - low;
  const scale = 200 / range;
  
  const wickTop = y;
  const wickBottom = y + 50;
  const bodyTop = y + (high - Math.max(open, close)) * scale * 0.25;
  const bodyBottom = y + (high - Math.min(open, close)) * scale * 0.25;
  const bodyHeight = Math.max(bodyBottom - bodyTop, 2);
  
  return (
    <g>
      {/* Wick */}
      <line
        x1={x + width / 2}
        y1={wickTop}
        x2={x + width / 2}
        y2={wickBottom}
        stroke={color}
        strokeWidth={1}
      />
      {/* Body */}
      <rect
        x={x + (width - candleWidth) / 2}
        y={bodyTop}
        width={candleWidth}
        height={bodyHeight}
        fill={isUp ? color : color}
        rx={1}
      />
    </g>
  );
};

interface TooltipPayload {
  payload?: CandlestickData;
}

const CustomTooltip = ({ active, payload }: { active?: boolean; payload?: TooltipPayload[] }) => {
  if (active && payload && payload.length > 0 && payload[0]?.payload) {
    const data = payload[0].payload;
    const isUp = data.close >= data.open;
    
    return (
      <div className="bg-card border border-border rounded-xl p-3 shadow-lg">
        <p className="text-sm font-medium mb-2">{data.date}</p>
        <div className="space-y-1 text-xs">
          <div className="flex justify-between gap-4">
            <span className="text-muted-foreground">Ouverture:</span>
            <span className="tabular-nums">{data.open.toFixed(2)}</span>
          </div>
          <div className="flex justify-between gap-4">
            <span className="text-muted-foreground">Haut:</span>
            <span className="tabular-nums">{data.high.toFixed(2)}</span>
          </div>
          <div className="flex justify-between gap-4">
            <span className="text-muted-foreground">Bas:</span>
            <span className="tabular-nums">{data.low.toFixed(2)}</span>
          </div>
          <div className="flex justify-between gap-4">
            <span className="text-muted-foreground">Clôture:</span>
            <span className={`tabular-nums font-medium ${isUp ? 'text-teal-600' : 'text-rose-600'}`}>
              {data.close.toFixed(2)}
            </span>
          </div>
          <div className="flex justify-between gap-4">
            <span className="text-muted-foreground">Volume:</span>
            <span className="tabular-nums">{(data.volume / 1000000).toFixed(2)}M</span>
          </div>
        </div>
      </div>
    );
  }
  return null;
};

export function CandlestickChart({ data, height = 400, showVolume = true, forecastData }: CandlestickChartProps) {
  const chartData = data.map(d => ({
    ...d,
    candleColor: d.close >= d.open ? '#2F8E92' : '#D14E5A',
  }));

  return (
    <ResponsiveContainer width="100%" height={height}>
      <ComposedChart data={chartData} margin={{ top: 20, right: 30, left: 0, bottom: 0 }}>
        <defs>
          <linearGradient id="forecastGradient" x1="0" y1="0" x2="0" y2="1">
            <stop offset="5%" stopColor="#2F8E92" stopOpacity={0.2}/>
            <stop offset="95%" stopColor="#2F8E92" stopOpacity={0}/>
          </linearGradient>
        </defs>
        <CartesianGrid strokeDasharray="3 3" stroke="hsl(var(--border))" opacity={0.5} />
        <XAxis 
          dataKey="date" 
          tick={{ fontSize: 11, fill: 'hsl(var(--muted-foreground))' }}
          tickFormatter={(value) => {
            const date = new Date(value);
            return `${date.getDate()}/${date.getMonth() + 1}`;
          }}
          axisLine={{ stroke: 'hsl(var(--border))' }}
          tickLine={false}
        />
        <YAxis 
          domain={['auto', 'auto']}
          tick={{ fontSize: 11, fill: 'hsl(var(--muted-foreground))' }}
          tickFormatter={(value) => value.toFixed(0)}
          axisLine={false}
          tickLine={false}
          width={50}
        />
        <Tooltip content={<CustomTooltip />} />
        
        {/* Forecast confidence band */}
        {forecastData && (
          <>
            <Area
              data={forecastData}
              type="monotone"
              dataKey="upper"
              stroke="none"
              fill="url(#forecastGradient)"
            />
            <Area
              data={forecastData}
              type="monotone"
              dataKey="lower"
              stroke="none"
              fill="transparent"
            />
          </>
        )}
        
        {/* Candlesticks */}
        <Bar 
          dataKey="close" 
          fill="#2F8E92"
          shape={<CustomCandle />}
        />
        
        {/* Volume bars */}
        {showVolume && (
          <Bar 
            dataKey="volume" 
            fill="hsl(var(--muted-foreground))"
            opacity={0.3}
            yAxisId="volume"
          />
        )}
        
        {showVolume && (
          <YAxis 
            yAxisId="volume"
            orientation="right"
            tick={{ fontSize: 10, fill: 'hsl(var(--muted-foreground))' }}
            tickFormatter={(value) => `${(value / 1000000).toFixed(1)}M`}
            axisLine={false}
            tickLine={false}
            width={40}
          />
        )}
      </ComposedChart>
    </ResponsiveContainer>
  );
}
