package com.aifinance.sim;
import android.content.Context;
import android.graphics.*;
import android.view.View;
import org.json.*;
public class CandleChart extends View {
 final JSONObject data; final Paint p=new Paint(3);
 public CandleChart(Context c,JSONObject d){super(c);data=d;setContentDescription("Graphique historique OHLC");}
 float dp(float x){return x*getResources().getDisplayMetrics().density;}
 protected void onDraw(Canvas c){super.onDraw(c);p.setTextSize(dp(12));p.setColor(0xffaabac8);
 JSONArray a=data==null?null:data.optJSONArray("candles");if(a==null||a.length()<2){c.drawText("Historique indisponible",dp(8),dp(22),p);return;}
 int start=Math.max(0,a.length()-60),n=a.length()-start;double lo=Double.POSITIVE_INFINITY,hi=Double.NEGATIVE_INFINITY;
 for(int i=start;i<a.length();i++){JSONObject o=a.optJSONObject(i);if(o==null)return;double l=o.optDouble("low"),h=o.optDouble("high");if(!Double.isFinite(l)||!Double.isFinite(h)||l<=0||h<l)return;lo=Math.min(lo,l);hi=Math.max(hi,h);}
 if(hi<=lo){hi+=1;lo-=1;}float left=dp(8),right=getWidth()-dp(64),top=dp(16),bottom=getHeight()-dp(58);if(right<=left||bottom<=top)return;
 for(int i=0;i<5;i++){float y=top+(bottom-top)*i/4;p.setColor(0xff354451);c.drawLine(left,y,right,y,p);p.setColor(0xffaabac8);c.drawText(String.format(java.util.Locale.FRANCE,"%.2f",hi-(hi-lo)*i/4),right+dp(3),y+dp(4),p);}
 float step=(right-left)/n;for(int i=start;i<a.length();i++){JSONObject o=a.optJSONObject(i);double open=o.optDouble("open"),close=o.optDouble("close"),high=o.optDouble("high"),low=o.optDouble("low");if(!Double.isFinite(open)||!Double.isFinite(close)||open<low||open>high||close<low||close>high)continue;float x=left+(i-start+.5f)*step;float y1=top+(bottom-top)*(float)((hi-open)/(hi-lo)),y2=top+(bottom-top)*(float)((hi-close)/(hi-lo));p.setColor(close>=open?0xff44d9ad:0xfffa7885);c.drawLine(x,top+(bottom-top)*(float)((hi-high)/(hi-lo)),x,top+(bottom-top)*(float)((hi-low)/(hi-lo)),p);c.drawRect(x-step*.3f,Math.min(y1,y2),x+step*.3f,Math.max(Math.min(y1,y2)+1,Math.max(y1,y2)),p);}
 JSONArray ind=data.optJSONArray("indicators");JSONObject last=ind==null?null:ind.optJSONObject(ind.length()-1);p.setColor(0xffaabac8);if(last!=null){c.drawText("RSI 14 : "+fmt(last,"rsi")+"   MACD : "+fmt(last,"macd"),left,bottom+dp(23),p);c.drawText("Signal : "+fmt(last,"signal")+"   CHF",left,bottom+dp(43),p);}
 }
 String fmt(JSONObject o,String k){double v=o.optDouble(k);return Double.isFinite(v)?String.format(java.util.Locale.FRANCE,"%.2f",v):"—";}
}
