package com.androidroot.googlelaptop;

import android.app.Activity;
import android.os.Bundle;
import android.graphics.Color;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.view.Gravity;
import android.widget.*;

public class MainActivity extends Activity {
    int ink = Color.rgb(15,35,68), blue = Color.rgb(31,111,235);
    LinearLayout root;
    EditText address;
    GradientDrawable shape(int color,int radius) {
        GradientDrawable d=new GradientDrawable(); d.setColor(color); d.setCornerRadius(radius); return d;
    }
    TextView text(String s,int size,int color,boolean bold) {
        TextView t=new TextView(this); t.setText(s); t.setTextSize(size); t.setTextColor(color);
        if(bold)t.setTypeface(Typeface.DEFAULT,Typeface.BOLD); return t;
    }
    LinearLayout panel() {
        LinearLayout p=new LinearLayout(this); p.setOrientation(1); p.setPadding(20,18,20,18);
        p.setBackground(shape(Color.argb(225,255,255,255),28));
        LinearLayout.LayoutParams lp=new LinearLayout.LayoutParams(-1,-2); lp.setMargins(0,10,0,10); root.addView(p,lp); return p;
    }
    Button button(String s) {
        Button b=new Button(this); b.setText(s); b.setTextColor(Color.WHITE); b.setAllCaps(false);
        b.setTextSize(15); b.setBackground(shape(blue,60)); return b;
    }
    void info(String title,String message) {
        new android.app.AlertDialog.Builder(this).setTitle(title).setMessage(message).setPositiveButton("ОК",null).show();
    }
    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        getWindow().setStatusBarColor(Color.rgb(13,52,112));
        getWindow().setNavigationBarColor(Color.rgb(13,52,112));
        ScrollView scroll=new ScrollView(this);
        root=new LinearLayout(this); root.setOrientation(1); root.setPadding(22,24,22,24);
        root.setBackground(new GradientDrawable(GradientDrawable.Orientation.TL_BR,
            new int[]{Color.rgb(15,65,135),Color.rgb(70,166,232),Color.rgb(184,226,255)}));
        scroll.addView(root); setContentView(scroll);
        TextView title=text("Google Laptop",29,Color.WHITE,true); title.setGravity(Gravity.CENTER);
        root.addView(title,new LinearLayout.LayoutParams(-1,70));
        TextView sub=text("Подключение к компьютеру",15,Color.WHITE,false); sub.setGravity(Gravity.CENTER); root.addView(sub);

        LinearLayout account=panel(); account.addView(text("Аккаунт Google",19,ink,true));
        account.addView(text("Вход через Google требует настройки OAuth Client ID.",14,ink,false));
        Button sign=button("Настроить вход Google"); account.addView(sign);
        sign.setOnClickListener(v->info("Вход Google","Создай OAuth Client ID для Android в Google Cloud Console и добавь его в проект. Никогда не вводи пароль Google в это приложение."));

        LinearLayout connect=panel(); connect.addView(text("Подключение по IP",19,ink,true));
        connect.addView(text("Введи IPv4 или IPv6 компьютера в одной Wi‑Fi сети.",14,ink,false));
        address=new EditText(this); address.setSingleLine(true); address.setTextSize(16);
        address.setHint("192.168.1.10 или IPv6"); address.setInputType(android.text.InputType.TYPE_CLASS_TEXT);
        address.setBackground(shape(Color.rgb(239,246,255),18)); address.setPadding(16,12,16,12); connect.addView(address);
        Button join=button("Подключиться"); connect.addView(join);
        join.setOnClickListener(v->{String ip=address.getText().toString().trim(); if(ip.isEmpty()){address.setError("Введи IP-адрес");return;}
            info("Нужен Windows-компаньон","Адрес: "+ip+"\n\nДля управления компьютером на нём должна быть установлена отдельная программа Google Laptop. Она ещё не добавлена.");});

        LinearLayout discover=panel(); discover.addView(text("Поиск компьютеров",19,ink,true));
        discover.addView(text("Автоматическое обнаружение устройств появится после добавления Windows-компаньона.",14,ink,false));
        Button scan=button("Найти компьютеры"); discover.addView(scan);
        scan.setOnClickListener(v->info("Поиск устройств","Автоматический поиск будет добавлен на следующем этапе."));
        LinearLayout device=panel(); device.addView(text("Модель компьютера",19,ink,true));
        device.addView(text("Производитель и модель будут определяться после установки Windows-компаньона.",14,ink,false));
    }
}
