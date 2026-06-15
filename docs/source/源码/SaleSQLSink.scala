package mysqlsink

import org.apache.flink.streaming.api.functions.sink.RichSinkFunction
import objectclass.StringAndDouble
import java.sql.{Connection, DriverManager, PreparedStatement}

class SaleSQLSink (table:String) extends RichSinkFunction[StringAndDouble] with Serializable {
  // 定义连接的MySQL配置参数
  var conn:Connection = _
  var ps:PreparedStatement = _
  val user = "root"
  val password = "123456"
  val driver = "com.mysql.cj.jdbc.Driver"
  val url = "jdbc:mysql://master:3306/fk_shop"

  // 重写invoke方法
  override def invoke(value: StringAndDouble): Unit = {
   Class.forName(driver)
    conn = DriverManager.getConnection(url,user,password)
    val sql = "insert into " + table + " value(?,?)"
    ps = conn.prepareStatement(sql)
    ps.setString(1,value.getDate())
    ps.setDouble(2,value.getSale())
    ps.executeUpdate()
    if(ps != null) ps.close()
    if(conn != null) conn.close()
  }
}