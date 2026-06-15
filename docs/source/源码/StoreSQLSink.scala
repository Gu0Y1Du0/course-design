package mysqlsink

import objectclass.date_store_sale
import org.apache.flink.streaming.api.functions.sink.RichSinkFunction
import java.sql.{Connection, DriverManager, PreparedStatement}

class StoreSQLSink (table:String) extends RichSinkFunction[date_store_sale] with Serializable {
  // 定义连接的MySQL配置参数
  var conn:Connection = _
  var ps:PreparedStatement = _
  val user = "root"
  val password = "123456"
  val driver = "com.mysql.cj.jdbc.Driver"
  val url = "jdbc:mysql://master:3306/fk_shop"

  // 重写invoke方法
  override def invoke(value: date_store_sale): Unit = {
    Class.forName(driver)
    conn = DriverManager.getConnection(url,user,password)
    val sql = "insert into " + table + " value(?,?,?)"
    ps = conn.prepareStatement(sql)
    ps.setString(1,value.getDate())
    ps.setString(2,value.getStore())
    ps.setDouble(3,value.getSale())
    ps.executeUpdate()
    if(ps != null) ps.close()
    if(conn != null) conn.close()
  }
}