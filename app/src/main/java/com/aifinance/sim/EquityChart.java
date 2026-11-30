package com.aifinance.sim;
import android.content.Context;
import android.graphics.*;
import android.view.*;
import org.json.*;
import java.util.*;
public class EquityChart extends View {
 final ArrayList<JSONObject> points=new ArrayList<>(); final Paint p=new Paint(3);
 final ScaleGestureDetector scale; int visible,selected=-1;
 float left,right,top,bottom;
 public EquityChart(Context c,JSONArray data){super(c);
 if(data!=null)for(int i=0;i<data.length();i++){JSONObject o=data.optJSONObject(i);if(o!=null&&Double.isFinite(o.optDouble("equity"))&&o.optLong("stamp")>0)points.add(o);}
 visible=points.size();setContentDescription("Graphique de valeur du portefeuille en CHF. Pincer pour zoomer, toucher pour inspecter.");
 scale=new ScaleGestureDetector(c,new ScaleGestureDetector.SimpleOnScaleGestureListener(){public boolean onScale(ScaleGestureDetector d){visible=Math.max(2,Math.min(points.size(),Math.round(visible/d.getScaleFactor())));selected=-1;invalidate();return true;}});}
 float dp(float n){return n*getResources().getDisplayMetrics().density;}
 void label(Canvas c,String s,float x,float y,int color){p.setColor(color);p.setStyle(Paint.Style.FILL);p.setTextSize(dp(10));c.drawText(s,x,y,p);}
 protected void onDraw(Canvas c){super.onDraw(c);int n=points.size();if(n<2){label(c,"Historique insuffisant",dp(8),dp(20),0xffaabac8);return;}
 int start=Math.max(0,n-visible);left=dp(8);right=getWidth()-dp(65);top=dp(24);bottom=getHeight()-dp(24);if(right<=left||bottom<=top)return;
 double min=Double.POSITIVE_INFINITY,max=Double.NEGATIVE_INFINITY;
 for(int i=start;i<n;i++){double v=points.get(i).optDouble("equity");min=Math.min(min,v);max=Math.max(max,v);}
 double pad=Math.max(.5,(max-min)*.08);min-=pad;max+=pad;
 long first=points.get(start).optLong("stamp"),last=points.get(n-1).optLong("stamp");
 for(int i=0;i<=4;i++){float y=top+(bottom-top)*i/4;p.setColor(0xff354451);p.setStrokeWidth(dp(1));c.drawLine(left,y,right,y,p);label(c,String.format(Locale.FRANCE,"%.2f",max-(max-min)*i/4),right+dp(4),y+dp(3),0xffaabac8);}
 Path line=new Path();float sx=0,sy=0;
 for(int i=start;i<n;i++){JSONObject o=points.get(i);float x=left+(right-left)*(float)(o.optLong("stamp")-first)/Math.max(1,last-first);float y=top+(bottom-top)*(float)((max-o.optDouble("equity"))/(max-min));if(i==start)line.moveTo(x,y);else line.lineTo(x,y);if(i==selected){sx=x;sy=y;}}
 p.setColor(0xff44d9ad);p.setStyle(Paint.Style.STROKE);p.setStrokeWidth(dp(2));c.drawPath(line,p);p.setStyle(Paint.Style.FILL);
 java.text.SimpleDateFormat fmt=new java.text.SimpleDateFormat("dd/MM HH:mm",Locale.FRANCE);fmt.setTimeZone(TimeZone.getTimeZone("Europe/Zurich"));
 label(c,fmt.format(new Date(first*1000)),left,getHeight()-dp(5),0xffaabac8);label(c,fmt.format(new Date(last*1000)),Math.max(left,right-dp(65)),getHeight()-dp(5),0xffaabac8);
 if(selected>=start&&selected<n){p.setColor(0xffaabac8);p.setStrokeWidth(dp(1));c.drawLine(sx,top,sx,bottom,p);p.setColor(0xff44d9ad);c.drawCircle(sx,sy,dp(4),p);JSONObject o=points.get(selected);label(c,fmt.format(new Date(o.optLong("stamp")*1000))+"  •  "+String.format(Locale.FRANCE,"%.2f CHF",o.optDouble("equity")),left,dp(15),0xffedf4fa);}
 }
 public boolean onTouchEvent(MotionEvent e){if(points.size()<2)return false;scale.onTouchEvent(e);int action=e.getActionMasked();if(action==MotionEvent.ACTION_DOWN)getParent().requestDisallowInterceptTouchEvent(true);
 if(e.getPointerCount()==1&&!scale.isInProgress()&&(action==MotionEvent.ACTION_DOWN||action==MotionEvent.ACTION_MOVE)&&right>left){int start=Math.max(0,points.size()-visible);long first=points.get(start).optLong("stamp"),last=points.get(points.size()-1).optLong("stamp");double target=first+(last-first)*Math.max(0,Math.min(1,(e.getX()-left)/(right-left)));double best=Double.POSITIVE_INFINITY;for(int i=start;i<points.size();i++){double distance=Math.abs(points.get(i).optLong("stamp")-target);if(distance<best){best=distance;selected=i;}}invalidate();}
 if(action==MotionEvent.ACTION_UP||action==MotionEvent.ACTION_CANCEL){getParent().requestDisallowInterceptTouchEvent(false);if(action==MotionEvent.ACTION_UP)performClick();}return true;}
 public boolean performClick(){super.performClick();return true;}
}
