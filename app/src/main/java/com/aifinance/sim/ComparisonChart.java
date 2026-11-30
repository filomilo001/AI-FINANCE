package com.aifinance.sim;
import android.content.Context;
import android.graphics.*;
import android.view.View;
import org.json.*;
import java.util.*;
public class ComparisonChart extends View {
 final JSONArray history; final String asset; final Paint p=new Paint(3);
 final String[] strategies={"benchmark","momentum","contrarian"};
 final int[] colors={0xff5289d7,0xff44d9ad,0xfff2c45c};
 public ComparisonChart(Context c,JSONArray h,String a){super(c);history=h;asset=a;setContentDescription("Comparaison des performances nettes en pourcentage");}
 float dp(float x){return x*getResources().getDisplayMetrics().density;}
 protected void onDraw(Canvas c){super.onDraw(c);
 ArrayList<TreeMap<Long,Double>> series=new ArrayList<>();long first=Long.MAX_VALUE,last=Long.MIN_VALUE;double min=0,max=0;
 for(String strategy:strategies){TreeMap<Long,Double> points=new TreeMap<>();for(int i=0;i<history.length();i++){JSONObject h=history.optJSONObject(i);if(h==null||!asset.equals(h.optString("asset"))||!strategy.equals(h.optString("strategy")))continue;JSONArray a=h.optJSONArray("points");if(a==null)continue;for(int j=0;j<a.length();j++){JSONObject o=a.optJSONObject(j);if(o==null)continue;long t=o.optLong("stamp");double v=(o.optDouble("equity")-1000)/10;if(t>0&&Double.isFinite(v)){points.put(t,v);first=Math.min(first,t);last=Math.max(last,t);min=Math.min(min,v);max=Math.max(max,v);}}}series.add(points);}
 p.setTextSize(dp(11));p.setColor(0xffaabac8);if(first>=last){c.drawText("Historique insuffisant",dp(8),dp(20),p);return;}
 double pad=Math.max(.05,(max-min)*.1);min-=pad;max+=pad;float l=dp(8),r=getWidth()-dp(52),top=dp(12),bottom=getHeight()-dp(48);if(r<=l||bottom<=top)return;
 for(int i=0;i<5;i++){float y=top+(bottom-top)*i/4;p.setColor(0xff354451);c.drawLine(l,y,r,y,p);p.setColor(0xffaabac8);c.drawText(String.format(Locale.FRANCE,"%.2f%%",max-(max-min)*i/4),r+dp(3),y+dp(3),p);}
 for(int i=0;i<series.size();i++){Path path=new Path();boolean started=false;p.setColor(colors[i]);p.setStrokeWidth(dp(2));for(Map.Entry<Long,Double> e:series.get(i).entrySet()){float x=l+(r-l)*(float)(e.getKey()-first)/(last-first),y=top+(bottom-top)*(float)((max-e.getValue())/(max-min));if(!started){path.moveTo(x,y);started=true;}else path.lineTo(x,y);c.drawCircle(x,y,dp(2),p);}p.setStyle(Paint.Style.STROKE);c.drawPath(path,p);p.setStyle(Paint.Style.FILL);}
 String[] labels={"Référence","Tendance","Contrarienne"};for(int i=0;i<3;i++){p.setColor(colors[i]);c.drawText(labels[i],l+i*(getWidth()-l)/3,getHeight()-dp(12),p);}
 }
}
