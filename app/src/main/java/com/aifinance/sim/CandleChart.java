package com.aifinance.sim;
import android.content.Context;
import android.graphics.*;
import android.view.View;
import android.view.MotionEvent;
import android.view.ScaleGestureDetector;
import org.json.*;
public class CandleChart extends View {
 boolean showEma20=true,showEma50=true,showRsi=true,showMacd=true;
 public void setIndicator(String key,boolean enabled){switch(key){case "EMA20":showEma20=enabled;break;case "EMA50":showEma50=enabled;break;case "RSI":showRsi=enabled;break;case "MACD":showMacd=enabled;break;}invalidate();}
 int visible=60, offset=0, selected=-1; float lastX, drag; boolean moved; final ScaleGestureDetector scale;
 JSONArray trades=new JSONArray(); public void setTrades(JSONArray t){trades=t;invalidate();}
 final JSONObject data; final Paint p=new Paint(3);
 public CandleChart(Context c,JSONObject d){super(c);data=d;scale=new ScaleGestureDetector(c,new ScaleGestureDetector.SimpleOnScaleGestureListener(){public boolean onScale(ScaleGestureDetector detector){int total=count();visible=Math.max(8,Math.min(Math.max(8,total),Math.round(visible/detector.getScaleFactor())));offset=Math.min(offset,Math.max(0,total-visible));selected=-1;invalidate();return true;}});setContentDescription("Graphique historique OHLC");}
 float dp(float x){return x*getResources().getDisplayMetrics().density;}
 protected void onDraw(Canvas c){super.onDraw(c);p.setTextSize(dp(12));p.setColor(0xffaabac8);
 JSONArray a=data==null?null:data.optJSONArray("candles");if(a==null||a.length()<2){c.drawText("Historique indisponible",dp(8),dp(22),p);return;}
 int end=Math.max(1,a.length()-offset),start=Math.max(0,end-visible),n=end-start;double lo=Double.POSITIVE_INFINITY,hi=Double.NEGATIVE_INFINITY;
 for(int i=start;i<end;i++){JSONObject o=a.optJSONObject(i);if(o==null)return;double l=o.optDouble("low"),h=o.optDouble("high");if(!Double.isFinite(l)||!Double.isFinite(h)||l<=0||h<l)return;lo=Math.min(lo,l);hi=Math.max(hi,h);}
 JSONArray averages=data.optJSONArray("indicators");if(averages!=null&&averages.length()>=end)for(int i=start;i<end;i++){JSONObject v=averages.optJSONObject(i);if(v==null||v.optLong("stamp")!=a.optJSONObject(i).optLong("stamp"))continue;for(String k:new String[]{"ema20","ema50"}){if(("ema20".equals(k)&&!showEma20)||("ema50".equals(k)&&!showEma50))continue;double m=v.optDouble(k);if(Double.isFinite(m)&&m>0){lo=Math.min(lo,m);hi=Math.max(hi,m);}}}
 if(hi<=lo){hi+=1;lo-=1;}float left=dp(8),right=getWidth()-dp(64),top=dp(16),bottom=getHeight()*0.52f;if(right<=left||bottom<=top)return;
 for(int i=0;i<5;i++){float y=top+(bottom-top)*i/4;p.setColor(0xff354451);c.drawLine(left,y,right,y,p);p.setColor(0xffaabac8);c.drawText(String.format(java.util.Locale.FRANCE,"%.2f",hi-(hi-lo)*i/4),right+dp(3),y+dp(4),p);}
 float step=(right-left)/n;for(int i=start;i<end;i++){JSONObject o=a.optJSONObject(i);double open=o.optDouble("open"),close=o.optDouble("close"),high=o.optDouble("high"),low=o.optDouble("low");if(!Double.isFinite(open)||!Double.isFinite(close)||open<low||open>high||close<low||close>high)continue;float x=left+(i-start+.5f)*step;float y1=top+(bottom-top)*(float)((hi-open)/(hi-lo)),y2=top+(bottom-top)*(float)((hi-close)/(hi-lo));p.setColor(close>=open?0xff44d9ad:0xfffa7885);c.drawLine(x,top+(bottom-top)*(float)((hi-high)/(hi-lo)),x,top+(bottom-top)*(float)((hi-low)/(hi-lo)),p);c.drawRect(x-step*.3f,Math.min(y1,y2),x+step*.3f,Math.max(Math.min(y1,y2)+1,Math.max(y1,y2)),p);}
 if(averages!=null&&averages.length()>=end){boolean aligned=true;for(int i=start;i<end;i++){JSONObject v=averages.optJSONObject(i);if(v==null||v.optLong("stamp")!=a.optJSONObject(i).optLong("stamp"))aligned=false;}if(aligned){if(showEma20)indicatorLine(c,averages,start,end,left,step,top,bottom,lo,hi,"ema20",0xfff2c45c);if(showEma50)indicatorLine(c,averages,start,end,left,step,top,bottom,lo,hi,"ema50",0xff72a9ef);}}
 if(selected>=start&&selected<end){JSONObject o=a.optJSONObject(selected);float x=left+(selected-start+.5f)*step;p.setColor(0xffedf4fa);c.drawLine(x,top,x,bottom,p);p.setTextSize(dp(10));c.drawText("O "+fmt(o,"open")+" H "+fmt(o,"high")+" B "+fmt(o,"low")+" C "+fmt(o,"close"),left,dp(11),p);p.setTextSize(dp(12));}
 for(int j=0;j<trades.length();j++){JSONObject trade=trades.optJSONObject(j);if(trade==null)continue;long stamp=trade.optLong("stamp");double price=trade.optDouble("price");if(!Double.isFinite(price)||price<lo||price>hi)continue;for(int i=start;i<end;i++){long t=a.optJSONObject(i).optLong("stamp");long prev=i>0?a.optJSONObject(i-1).optLong("stamp"):t;if(stamp>prev&&stamp<=t){float x=left+(i-start+.5f)*step,y=top+(bottom-top)*(float)((hi-price)/(hi-lo));p.setColor("BUY".equals(trade.optString("action"))?0xff44d9ad:0xfffa7885);c.drawCircle(x,y,dp(4),p);break;}}}
 drawIndicators(c,start,end,left,right,bottom+dp(16));
 JSONArray ind=data.optJSONArray("indicators");JSONObject last=ind==null?null:ind.optJSONObject(ind.length()-1);p.setColor(0xffaabac8);if(last!=null){c.drawText((showRsi?"RSI 14 : "+fmt(last,"rsi"):"")+(showMacd?"   MACD : "+fmt(last,"macd"):""),left,getHeight()-dp(23),p);if(showMacd)c.drawText("Signal : "+fmt(last,"signal")+"   CHF",left,getHeight()-dp(7),p);}
 }
 void drawIndicators(Canvas c,int start,int end,float left,float right,float top){
 JSONArray a=data.optJSONArray("indicators");if(a==null||a.length()<end)return;
 float bottom=getHeight()-dp(42),mid=(top+bottom)/2;if(bottom-top<dp(40))return;
 p.setTextSize(dp(10));p.setColor(0xffaabac8);if(showRsi)c.drawText("RSI 14",left,top,p);if(showMacd)c.drawText("MACD 12/26/9",left,mid,p);
 float rt=top+dp(5),rb=mid-dp(5),mt=mid+dp(5),mb=bottom;
 p.setColor(0xff354451);if(showRsi)for(int level:new int[]{30,70}){float y=rb-(rb-rt)*level/100f;c.drawLine(left,y,right,y,p);}
 double bound=0;for(int i=start;i<end;i++){JSONObject o=a.optJSONObject(i);if(o==null)continue;for(String k:new String[]{"macd","signal","histogram"}){double v=o.optDouble(k);if(Double.isFinite(v))bound=Math.max(bound,Math.abs(v));}}
 if(bound==0)bound=1;float step=(right-left)/(end-start),zero=(mt+mb)/2;
 for(int i=start;i<end;i++){JSONObject o=a.optJSONObject(i);if(o==null)continue;if(!showMacd)continue;double v=o.optDouble("histogram");if(!Double.isFinite(v))continue;float x=left+(i-start+.5f)*step,y=zero-(float)(v/bound)*(mb-mt)/2;p.setColor(v>=0?0xff44d9ad:0xfffa7885);c.drawRect(x-step*.25f,Math.min(y,zero),x+step*.25f,Math.max(y,zero),p);}
 if(showRsi)indicatorLine(c,a,start,end,left,step,rt,rb,0,100,"rsi",0xffb69af2);
 if(showMacd)indicatorLine(c,a,start,end,left,step,mt,mb,-bound,bound,"macd",0xff72a9ef);
 indicatorLine(c,a,start,end,left,step,mt,mb,-bound,bound,"signal",0xfff2c45c);
 }
 void indicatorLine(Canvas c,JSONArray a,int start,int end,float left,float step,float top,float bottom,double min,double max,String key,int color){Path path=new Path();boolean active=false;for(int i=start;i<end;i++){JSONObject o=a.optJSONObject(i);double v=o==null?Double.NaN:o.optDouble(key);if(!Double.isFinite(v)){active=false;continue;}float x=left+(i-start+.5f)*step,y=bottom-(bottom-top)*(float)((v-min)/(max-min));if(active)path.lineTo(x,y);else path.moveTo(x,y);active=true;}p.setColor(color);p.setStyle(Paint.Style.STROKE);p.setStrokeWidth(dp(1.5f));c.drawPath(path,p);p.setStyle(Paint.Style.FILL);}
 public void setWindowDays(int days){JSONArray a=data==null?null:data.optJSONArray("candles");if(a==null||a.length()<2)return;JSONObject last=a.optJSONObject(a.length()-1);if(last==null)return;long cutoff=last.optLong("stamp")-days*86400L;int start=a.length()-1;while(start>0){JSONObject prev=a.optJSONObject(start-1);if(prev==null||prev.optLong("stamp")<cutoff)break;start--;}visible=Math.max(2,a.length()-start);offset=0;selected=-1;invalidate();}
 int count(){JSONArray a=data==null?null:data.optJSONArray("candles");return a==null?0:a.length();}
 public boolean onTouchEvent(MotionEvent e){if(count()<2)return false;scale.onTouchEvent(e);switch(e.getActionMasked()){case MotionEvent.ACTION_DOWN:lastX=e.getX();drag=0;moved=false;getParent().requestDisallowInterceptTouchEvent(true);return true;case MotionEvent.ACTION_POINTER_DOWN:moved=true;return true;case MotionEvent.ACTION_MOVE:if(!scale.isInProgress()&&e.getPointerCount()==1){float dx=e.getX()-lastX;drag+=dx;float step=Math.max(1,(getWidth()-dp(72))/Math.min(visible,count()));int shift=(int)(drag/step);if(shift!=0){offset=Math.max(0,Math.min(Math.max(0,count()-visible),offset+shift));drag-=shift*step;moved=true;selected=-1;invalidate();}}lastX=e.getX();return true;case MotionEvent.ACTION_UP:if(!moved){int end=count()-offset,start=Math.max(0,end-visible);selected=Math.max(start,Math.min(end-1,start+(int)((e.getX()-dp(8))/Math.max(1,getWidth()-dp(72))*(end-start))));invalidate();performClick();}getParent().requestDisallowInterceptTouchEvent(false);return true;case MotionEvent.ACTION_CANCEL:getParent().requestDisallowInterceptTouchEvent(false);return true;default:return true;}}
 public boolean performClick(){super.performClick();return true;}
 String fmt(JSONObject o,String k){double v=o.optDouble(k);return Double.isFinite(v)?String.format(java.util.Locale.FRANCE,"%.2f",v):"—";}
}
