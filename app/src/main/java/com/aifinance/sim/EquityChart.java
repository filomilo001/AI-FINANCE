package com.aifinance.sim;
import android.content.Context;
import android.graphics.*;
import android.view.View;
import org.json.*;
public class EquityChart extends View {
 final JSONArray points; final Paint p=new Paint(3);
 public EquityChart(Context c,JSONArray points){super(c);this.points=points;}
 protected void onDraw(Canvas c){super.onDraw(c);int n=points==null?0:points.length();p.setColor(Color.DKGRAY);p.setTextSize(24);
 if(n<2){c.drawText("Historique insuffisant",8,30,p);return;}
 double min=1000,max=1000;for(int i=0;i<n;i++){double v=points.optJSONObject(i).optDouble("equity",1000);min=Math.min(min,v);max=Math.max(max,v);}
 if(max-min<1){min-=.5;max+=.5;}
 long first=points.optJSONObject(0).optLong("stamp"),last=points.optJSONObject(n-1).optLong("stamp");
 float w=getWidth()-16,h=getHeight()-40; Path line=new Path();
 for(int i=0;i<n;i++){JSONObject o=points.optJSONObject(i);float x=8+w*(o.optLong("stamp")-first)/Math.max(1,last-first);float y=8+h*(float)((max-o.optDouble("equity"))/(max-min));if(i==0)line.moveTo(x,y);else line.lineTo(x,y);}
 p.setColor(0xff167b63);p.setStyle(Paint.Style.STROKE);p.setStrokeWidth(3);c.drawPath(line,p);p.setStyle(Paint.Style.FILL);p.setColor(Color.DKGRAY);c.drawText(String.format(java.util.Locale.FRANCE,"%.2f – %.2f CHF",min,max),8,getHeight()-5,p);
 }
}
