package sh.paseo.islandcheck

import android.Manifest
import android.app.Activity
import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import android.os.Bundle
import android.os.Handler
import android.os.Looper
import android.provider.Settings
import android.widget.Button
import android.widget.LinearLayout
import android.widget.TextView

class MainActivity : Activity() {
  private lateinit var status: TextView
  override fun onCreate(savedInstanceState: Bundle?) {
    super.onCreate(savedInstanceState)
    val layout = LinearLayout(this).apply {
      orientation = LinearLayout.VERTICAL
      setPadding(40, 120, 40, 40)
    }
    fun text(value: String, size: Float) { layout.addView(TextView(this).apply { text = value; textSize = size; setPadding(0, 0, 0, 32) }) }
    text("中央灵动岛验证", 26f)
    text("验证你手机顶端中央的小胶囊。使用与 T3 Code 相同的 Android 实时活动接口。", 17f)
    text("点击开始后回到桌面。测试会显示“执行中”，15 秒后变为“待输入”。60 秒后结束。这里不会运行真实编程任务。", 17f)
    fun button(label: String, action: () -> Unit) { layout.addView(Button(this).apply { text = label; setOnClickListener { action() } }) }
    button("开始测试") {
      if (checkSelfPermission(Manifest.permission.POST_NOTIFICATIONS) != PackageManager.PERMISSION_GRANTED) requestPermissions(arrayOf(Manifest.permission.POST_NOTIFICATIONS), 7)
      else startDemo()
    }
    button("系统实时活动设置") {
      try { startActivity(Intent(Settings.ACTION_APP_NOTIFICATION_PROMOTION_SETTINGS).putExtra(Settings.EXTRA_APP_PACKAGE, packageName)) }
      catch (_: android.content.ActivityNotFoundException) { startActivity(Intent(Settings.ACTION_APP_NOTIFICATION_SETTINGS).putExtra(Settings.EXTRA_APP_PACKAGE, packageName)) }
    }
    button("结束测试") { Demo.stop(this); status.text = "测试已结束。" }
    status = TextView(this).apply { textSize = 16f; setPadding(0, 30, 0, 0) }
    layout.addView(status)
    setContentView(layout)
  }
  override fun onResume() { super.onResume(); if (::status.isInitialized) status.text = if (getSystemService(NotificationManager::class.java).canPostPromotedNotifications()) "系统已允许实时活动。请以顶端中央实际显示为准。" else "系统尚未允许实时活动，请打开上方设置。" }
  private fun startDemo() {
    if (!getSystemService(NotificationManager::class.java).areNotificationsEnabled()) { status.text = "请在系统设置中允许通知和实时活动。"; return }
    Demo.start(applicationContext)
    status.text = "测试已开始，请回到桌面查看中央小胶囊。"
  }
  override fun onRequestPermissionsResult(requestCode: Int, permissions: Array<out String>, results: IntArray) {
    super.onRequestPermissionsResult(requestCode, permissions, results)
    if (requestCode == 7 && results.firstOrNull() == PackageManager.PERMISSION_GRANTED) startDemo()
  }
}

class DismissReceiver : BroadcastReceiver() {
  override fun onReceive(context: Context, intent: Intent) { Demo.stop(context) }
}

object Demo {
  private const val CHANNEL = "agent-activity"
  private const val ID = 9455
  private val handler = Handler(Looper.getMainLooper())
  private var run = 0
  fun start(context: Context) {
    stop(context)
    val current = run
    val manager = context.getSystemService(NotificationManager::class.java)
    manager.createNotificationChannel(NotificationChannel(CHANNEL, "实时任务状态", NotificationManager.IMPORTANCE_LOW))
    show(context, "执行中", "正在执行测试任务")
    handler.postDelayed({ if (run == current) show(context, "待输入", "测试任务等待你的输入") }, 15_000)
    handler.postDelayed({ if (run == current) stop(context) }, 60_000)
  }
  fun stop(context: Context) {
    run += 1
    handler.removeCallbacksAndMessages(null)
    context.getSystemService(NotificationManager::class.java).cancel(ID)
  }
  private fun show(context: Context, chip: String, body: String) {
    val open = PendingIntent.getActivity(context, 0, Intent(context, MainActivity::class.java), PendingIntent.FLAG_IMMUTABLE or PendingIntent.FLAG_UPDATE_CURRENT)
    val dismiss = PendingIntent.getBroadcast(context, 0, Intent(context, DismissReceiver::class.java), PendingIntent.FLAG_IMMUTABLE or PendingIntent.FLAG_UPDATE_CURRENT)
    val builder = Notification.Builder(context, CHANNEL)
      .setSmallIcon(R.drawable.ic_live_update)
      .setContentTitle("Paseo 灵动岛测试")
      .setContentText(body)
      .setStyle(Notification.BigTextStyle().bigText(body))
      .setOngoing(true).setOnlyAlertOnce(true).setShowWhen(false)
      .setColorized(false).setVisibility(Notification.VISIBILITY_PRIVATE)
      .setShortCriticalText(chip).setTimeoutAfter(60_000)
      .setContentIntent(open).setDeleteIntent(dismiss)
      .addAction(Notification.Action.Builder(null, "结束测试", dismiss).build())
      .addExtras(Bundle().apply { putBoolean("android.requestPromotedOngoing", true) })
    try { context.getSystemService(NotificationManager::class.java).notify(ID, builder.build()) }
    catch (_: SecurityException) { stop(context) }
  }
}
