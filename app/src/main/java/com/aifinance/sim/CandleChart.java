package com.aifinance.sim;
import android.content.Context;
import android.graphics.*;
import android.view.View;
import android.view.MotionEvent;
import android.view.ScaleGestureDetector;
import org.json.*;
public class CandleChart extends View {
 int visible=60, offset=0, selected=-1; float lastX, drag; boolean moved; final ScaleGestureDetector scale;
 final JSONObject data; final Paint p=new Paint(3);
 public CandleChart(Context c,JSONObject d){super(c);data=d;scale=new ScaleGestureDetector(c,new ScaleGestureDetector.SimpleOnScaleGestureListener(){public boolean onScale(ScaleGestureDetector detector){int total=count();visible=Math.max(8,Math.min(Math.max(8,total),Math.round(visible/detector.getScaleFactor())));offset=Math.min(offset,Math.max(0,total-visible));selected=-1;invalidate();return true;}});setContentDescription("Graphique historique OHLC");}
 float dp(float x){return x*getResources().getDisplayMetrics().density;}
 protected void onDraw(Canvas c){super.onDraw(c);p.setTextSize(dp(12));p.setColor(0xffaabac8);
 JSONArray a=data==null?null:data.optJSONArray("candles");if(a==null||a.length()<2){c.drawText("Historique indisponible",dp(8),dp(22),p);return;}
 int end=Math.max(1,a.length()-offset),start=Math.max(0,end-visible),n=end-start;double lo=Double.POSITIVE_INFINITY,hi=Double.NEGATIVE_INFINITY;
 for(int i=start;i<end;i++){JSONObject o=a.optJSONObject(i);if(o==null)return;double l=o.optDouble("low"),h=o.optDouble("high");if(!Double.isFinite(l)||!Double.isFinite(h)||l<=0||h<l)return;lo=Math.min(lo,l);hi=Math.max(hi,h);}
 if(hi<=lo){hi+=1;lo-=1;}float left=dp(8),right=getWidth()-dp(64),top=dp(16),bottom=getHeight()-dp(58);if(right<=left||bottom<=top)return;
 for(int i=0;i<5;i++){float y=top+(bottom-top)*i/4;p.setColor(0xff354451);c.drawLine(left,y,right,y,p);p.setColor(0xffaabac8);c.drawText(String.format(java.util.Locale.FRANCE,"%.2f",hi-(hi-lo)*i/4),right+dp(3),y+dp(4),p);}
 float step=(right-left)/n;for(int i=start;i<end;i++){JSONObject o=a.optJSONObject(i);double open=o.optDouble("open"),close=o.optDouble("close"),high=o.optDouble("high"),low=o.optDouble("low");if(!Double.isFinite(open)||!Double.isFinite(close)||open<low||open>high||close<low||close>high)continue;float x=left+(i-start+.5f)*step;float y1=top+(bottom-top)*(float)((hi-open)/(hi-lo)),y2=top+(bottom-top)*(float)((hi-close)/(hi-lo));p.setColor(close>=open?0xff44d9ad:0xfffa7885);c.drawLine(x,top+(bottom-top)*(float)((hi-high)/(hi-lo)),x,top+(bottom-top)*(float)((hi-low)/(hi-lo)),p);c.drawRect(x-step*.3f,Math.min(y1,y2),x+step*.3f,Math.max(Math.min(y1,y2)+1,Math.max(y1,y2)),p);}
 if(selected>=start&&selected<end){JSONObject o=a.optJSONObject(selected);float x=left+(selected-start+.5f)*step;p.setColor(0xffedf4fa);c.drawLine(x,top,x,bottom,p);p.setTextSize(dp(10));c.drawText("O "+fmt(o,"open")+" H "+fmt(o,"high")+" B "+fmt(o,"low")+" C "+fmt(o,"close"),left,dp(11),p);p.setTextSize(dp(12));}
 JSONArray ind=data.optJSONArray("indicators");JSONObject last=ind==null?null:ind.optJSONObject(ind.length()-1);p.setColor(0xffaabac8);if(last!=null){c.drawText("RSI 14 : "+fmt(last,"rsi")+"   MACD : "+fmt(last,"macd"),left,bottom+dp(23),p);c.drawText("Signal : "+fmt(last,"signal")+"   CHF",left,bottom+dp(43),p);}
 }
 int count(){JSONArray a=data==null?null:data.optJSONArray("candles");return a==null?0:a.length();}
 public boolean onTouchEvent(MotionEvent e){if(count()<2)return false;scale.onTouchEvent(e);switch(e.getActionMasked()){case MotionEvent.ACTION_DOWN:lastX=e.getX();drag=0;moved=false;getParent().requestDisallowInterceptTouchEvent(true);return true;case MotionEvent.ACTION_POINTER_DOWN:moved=true;return true;case MotionEvent.ACTION_MOVE:if(!scale.isInProgress()&&e.getPointerCount()==1){float dx=e.getX()-lastX;drag+=dx;float step=Math.max(1,(getWidth()-dp(72))/Math.min(visible,count()));int shift=(int)(drag/step);if(shift!=0){offset=Math.max(0,Math.min(Math.max(0,count()-visible),offset+shift));drag-=shift*step;moved=true;selected=-1;invalidate();}}lastX=e.getX();return true;case MotionEvent.ACTION_UP:if(!moved){int end=count()-offset,start=Math.max(0,end-visible);selected=Math.max(start,Math.min(end-1,start+(int)((e.getX()-dp(8))/Math.max(1,getWidth()-dp(72))*(end-start))));invalidate();performClick();}getParent().requestDisallowInterceptTouchEvent(false);return true;case MotionEvent.ACTION_CANCEL:getParent().requestDisallowInterceptTouchEvent(false);return true;default:return true;}}
 public boolean performClick(){super.performClick();return true;}
 String fmt(JSONObject o,String k){double v=o.optDouble(k);return Double.isFinite(v)?String.format(java.util.Locale.FRANCE,"%.2f",v):"—";}
}
