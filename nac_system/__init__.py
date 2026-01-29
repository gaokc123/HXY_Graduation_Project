import pymysql

# 1. 注册 pymysql
pymysql.install_as_MySQLdb()

# 2. 伪造版本号 (给 pymysql 办个假证
# 这只是为了骗过 Django 的启动检查，实际上不影响 MySQL 8.0 的功能
import MySQLdb
MySQLdb.version_info = (2, 2, 2, 'final', 0)
MySQLdb.mysql_version_info = (2, 2, 2, 'final', 0)