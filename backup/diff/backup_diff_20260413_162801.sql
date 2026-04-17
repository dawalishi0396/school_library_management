-- MySQL dump 10.13  Distrib 8.0.44, for Win64 (x86_64)
--
-- Host: localhost    Database: school_library
-- ------------------------------------------------------
-- Server version	8.0.44

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!50503 SET NAMES utf8mb4 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

--
-- Table structure for table `ai_modify_operations`
--

DROP TABLE IF EXISTS `ai_modify_operations`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ai_modify_operations` (
  `id` int NOT NULL AUTO_INCREMENT,
  `session_id` varchar(50) DEFAULT NULL,
  `operation_seq` int DEFAULT '0',
  `user_input` varchar(500) DEFAULT NULL,
  `ai_response` longtext,
  `operation_type` enum('INSERT','DELETE','UPDATE','SELECT') DEFAULT 'SELECT',
  `table_name` varchar(100) DEFAULT NULL,
  `original_sql` longtext,
  `reverse_sql` longtext,
  `affected_rows` int DEFAULT '0',
  `status` enum('pending','confirmed','executed','reverted','failed') DEFAULT 'pending',
  `confirmation_at` timestamp NULL DEFAULT NULL,
  `executed_at` timestamp NULL DEFAULT NULL,
  `reverted_at` timestamp NULL DEFAULT NULL,
  `depends_on_operation_id` int DEFAULT NULL,
  `depended_by_operation_ids` longtext,
  `affected_primary_keys` longtext,
  `error_message` longtext,
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `idx_session` (`session_id`),
  KEY `idx_status` (`status`),
  KEY `idx_table` (`table_name`)
) ENGINE=InnoDB AUTO_INCREMENT=7 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ai_modify_operations`
--

LOCK TABLES `ai_modify_operations` WRITE;
/*!40000 ALTER TABLE `ai_modify_operations` DISABLE KEYS */;
INSERT INTO `ai_modify_operations` VALUES (1,'test-session-01',1,'添加一本新书','{\"operation_type\": \"INSERT\", \"table\": \"books\", \"reason\": \"测试添加图书\"}','INSERT','books','INSERT INTO books VALUES ...','DELETE FROM books WHERE ...',0,'confirmed','2026-04-13 06:50:47',NULL,NULL,NULL,NULL,NULL,NULL,'2026-04-13 06:50:47'),(2,'test-session-01',2,'添加一本新书','{\"operation_type\": \"INSERT\", \"table\": \"books\", \"reason\": \"测试添加图书\"}','INSERT','books','INSERT INTO books VALUES ...','DELETE FROM books WHERE ...',0,'confirmed','2026-04-13 06:52:05',NULL,NULL,NULL,NULL,NULL,NULL,'2026-04-13 06:52:05'),(3,'test-session-01',3,'添加一本新书','{\"operation_type\": \"INSERT\", \"table\": \"books\", \"reason\": \"测试添加图书\"}','INSERT','books','INSERT INTO books VALUES ...','DELETE FROM books WHERE ...',0,'confirmed','2026-04-13 06:54:55',NULL,NULL,NULL,NULL,NULL,NULL,'2026-04-13 06:54:55'),(4,'test-session-01',4,'添加一本新书','{\"operation_type\": \"INSERT\", \"table\": \"books\", \"reason\": \"测试添加图书\"}','INSERT','books','INSERT INTO books VALUES ...','DELETE FROM books WHERE ...',0,'confirmed','2026-04-13 06:55:52',NULL,NULL,NULL,NULL,NULL,NULL,'2026-04-13 06:55:52'),(5,'test-session-01',5,'添加一本新书','{\"operation_type\": \"INSERT\", \"table\": \"books\", \"reason\": \"测试添加图书\"}','INSERT','books','INSERT INTO books VALUES ...','DELETE FROM books WHERE ...',0,'confirmed','2026-04-13 06:57:45',NULL,NULL,NULL,NULL,NULL,NULL,'2026-04-13 06:57:45'),(6,'2e959d5e',1,'添加图书种类 商业经营','{\"operation_type\": \"INSERT\", \"table\": \"categories\", \"sql\": \"INSERT INTO categories (`类别id`, `类别名称`) VALUES (\'COM001\', \'商业经营\')\", \"reverse_sql\": \"DELETE FROM categories WHERE `类别id` = \'COM001\'\", \"affected_rows_estimate\": 1, \"reason\": \"添加新的图书分类用于图书管理\", \"requires_confirmation\": true, \"risk_level\": \"low\"}','INSERT','categories','INSERT INTO categories (`类别id`, `类别名称`) VALUES (\'COM001\', \'商业经营\')','DELETE FROM categories WHERE `类别id` = \'COM001\'',0,'executed','2026-04-13 06:58:09','2026-04-13 06:58:09',NULL,NULL,NULL,NULL,NULL,'2026-04-13 06:58:09');
/*!40000 ALTER TABLE `ai_modify_operations` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Temporary view structure for view `book_info_view`
--

DROP TABLE IF EXISTS `book_info_view`;
/*!50001 DROP VIEW IF EXISTS `book_info_view`*/;
SET @saved_cs_client     = @@character_set_client;
/*!50503 SET character_set_client = utf8mb4 */;
/*!50001 CREATE VIEW `book_info_view` AS SELECT 
 1 AS `索书号`,
 1 AS `书名`,
 1 AS `作者`,
 1 AS `出版社名称`,
 1 AS `类别名称`,
 1 AS `总数`,
 1 AS `在库数量`*/;
SET character_set_client = @saved_cs_client;

--
-- Table structure for table `books`
--

DROP TABLE IF EXISTS `books`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `books` (
  `索书号` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL,
  `书名` varchar(200) COLLATE utf8mb4_unicode_ci NOT NULL,
  `作者` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL,
  `出版社` int NOT NULL,
  `类别id` int NOT NULL,
  `总数` int NOT NULL,
  `在库数量` int NOT NULL,
  PRIMARY KEY (`索书号`),
  KEY `出版社` (`出版社`),
  KEY `类别id` (`类别id`),
  CONSTRAINT `books_ibfk_1` FOREIGN KEY (`出版社`) REFERENCES `publishers` (`出版社号`),
  CONSTRAINT `books_ibfk_2` FOREIGN KEY (`类别id`) REFERENCES `categories` (`类别id`),
  CONSTRAINT `books_chk_1` CHECK ((`总数` > 0)),
  CONSTRAINT `books_chk_2` CHECK ((`在库数量` >= 0)),
  CONSTRAINT `books_chk_3` CHECK ((`在库数量` <= `总数`))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `books`
--

LOCK TABLES `books` WRITE;
/*!40000 ALTER TABLE `books` DISABLE KEYS */;
INSERT INTO `books` VALUES ('G434/004','现代教育技术','李芒',4,4,15,15),('I247.5/002','三体','刘慈欣',2,2,5,5),('J06/006','设计心理学','唐纳德·诺曼',6,6,6,6),('K825.6/003','毛泽东传','罗斯·特里尔',3,3,8,8),('N49/005','时间简史','霍金',5,5,7,7),('TP311.13/001','数据库系统概论','王珊',1,1,10,10);
/*!40000 ALTER TABLE `books` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Temporary view structure for view `borrow_info_view`
--

DROP TABLE IF EXISTS `borrow_info_view`;
/*!50001 DROP VIEW IF EXISTS `borrow_info_view`*/;
SET @saved_cs_client     = @@character_set_client;
/*!50503 SET character_set_client = utf8mb4 */;
/*!50001 CREATE VIEW `borrow_info_view` AS SELECT 
 1 AS `借阅记录编号`,
 1 AS `读者卡号`,
 1 AS `读者姓名`,
 1 AS `索书号`,
 1 AS `书名`,
 1 AS `借阅日期`,
 1 AS `应还日期`,
 1 AS `归还日期`,
 1 AS `借阅状态`,
 1 AS `预计罚款`*/;
SET character_set_client = @saved_cs_client;

--
-- Table structure for table `borrow_records`
--

DROP TABLE IF EXISTS `borrow_records`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `borrow_records` (
  `借阅记录编号` int NOT NULL AUTO_INCREMENT,
  `读者卡号` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL,
  `索书号` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL,
  `借阅日期` date NOT NULL,
  `应还日期` date NOT NULL,
  `归还日期` date DEFAULT NULL,
  `状态` enum('借出中','已归还','已逾期') COLLATE utf8mb4_unicode_ci DEFAULT '借出中',
  PRIMARY KEY (`借阅记录编号`),
  KEY `读者卡号` (`读者卡号`),
  KEY `索书号` (`索书号`),
  CONSTRAINT `borrow_records_ibfk_1` FOREIGN KEY (`读者卡号`) REFERENCES `readers` (`读者卡号`),
  CONSTRAINT `borrow_records_ibfk_2` FOREIGN KEY (`索书号`) REFERENCES `books` (`索书号`),
  CONSTRAINT `borrow_records_chk_1` CHECK ((`应还日期` > `借阅日期`)),
  CONSTRAINT `borrow_records_chk_2` CHECK (((`归还日期` is null) or (`归还日期` >= `借阅日期`)))
) ENGINE=InnoDB AUTO_INCREMENT=7 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `borrow_records`
--

LOCK TABLES `borrow_records` WRITE;
/*!40000 ALTER TABLE `borrow_records` DISABLE KEYS */;
INSERT INTO `borrow_records` VALUES (1,'R2023001','TP311.13/001','2026-01-30','2026-03-01','2026-03-05','已归还'),(2,'R2023002','I247.5/002','2026-02-03','2026-03-05','2026-03-10','已归还'),(3,'R2023003','K825.6/003','2026-02-08','2026-03-10','2026-03-15','已归还'),(4,'R2023004','G434/004','2026-02-13','2026-03-15','2026-03-20','已归还'),(5,'R2023005','N49/005','2026-02-18','2026-03-20','2026-03-25','已归还'),(6,'R2023006','J06/006','2026-02-23','2026-03-25','2026-03-30','已归还');
/*!40000 ALTER TABLE `borrow_records` ENABLE KEYS */;
UNLOCK TABLES;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = utf8mb4 */ ;
/*!50003 SET character_set_results = utf8mb4 */ ;
/*!50003 SET collation_connection  = utf8mb4_general_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'ONLY_FULL_GROUP_BY,STRICT_TRANS_TABLES,NO_ZERO_IN_DATE,NO_ZERO_DATE,ERROR_FOR_DIVISION_BY_ZERO,NO_ENGINE_SUBSTITUTION' */ ;
DELIMITER ;;
/*!50003 CREATE*/ /*!50017 DEFINER=`root`@`localhost`*/ /*!50003 TRIGGER `after_borrow_insert` AFTER INSERT ON `borrow_records` FOR EACH ROW BEGIN UPDATE books SET 在库数量 = 在库数量 - 1 WHERE 索书号 = NEW.索书号; UPDATE readers SET 总借书次数 = 总借书次数 + 1, 当前借出数 = 当前借出数 + 1, 上次借书时间 = NOW() WHERE 读者卡号 = NEW.读者卡号; END */;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = utf8mb4 */ ;
/*!50003 SET character_set_results = utf8mb4 */ ;
/*!50003 SET collation_connection  = utf8mb4_general_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'ONLY_FULL_GROUP_BY,STRICT_TRANS_TABLES,NO_ZERO_IN_DATE,NO_ZERO_DATE,ERROR_FOR_DIVISION_BY_ZERO,NO_ENGINE_SUBSTITUTION' */ ;
DELIMITER ;;
/*!50003 CREATE*/ /*!50017 DEFINER=`root`@`localhost`*/ /*!50003 TRIGGER `after_return_update` AFTER UPDATE ON `borrow_records` FOR EACH ROW BEGIN IF OLD.归还日期 IS NULL AND NEW.归还日期 IS NOT NULL THEN UPDATE books SET 在库数量 = 在库数量 + 1 WHERE 索书号 = NEW.索书号; UPDATE readers SET 当前借出数 = 当前借出数 - 1 WHERE 读者卡号 = NEW.读者卡号; IF NEW.归还日期 > NEW.应还日期 THEN UPDATE readers SET 总超期次数 = 总超期次数 + 1 WHERE 读者卡号 = NEW.读者卡号; END IF; END IF; END */;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = utf8mb4 */ ;
/*!50003 SET character_set_results = utf8mb4 */ ;
/*!50003 SET collation_connection  = utf8mb4_general_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'ONLY_FULL_GROUP_BY,STRICT_TRANS_TABLES,NO_ZERO_IN_DATE,NO_ZERO_DATE,ERROR_FOR_DIVISION_BY_ZERO,NO_ENGINE_SUBSTITUTION' */ ;
DELIMITER ;;
/*!50003 CREATE*/ /*!50017 DEFINER=`root`@`localhost`*/ /*!50003 TRIGGER `after_return_fine` AFTER UPDATE ON `borrow_records` FOR EACH ROW BEGIN DECLARE days_overdue INT; DECLARE fine_amount DECIMAL(10,2); IF OLD.归还日期 IS NULL AND NEW.归还日期 IS NOT NULL AND NEW.归还日期 > NEW.应还日期 THEN SET days_overdue = DATEDIFF(NEW.归还日期, NEW.应还日期); SET fine_amount = days_overdue * 1.00; INSERT INTO fines(借阅记录编号, 罚款金额) VALUES(NEW.借阅记录编号, fine_amount); END IF; END */;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = utf8mb4 */ ;
/*!50003 SET character_set_results = utf8mb4 */ ;
/*!50003 SET collation_connection  = utf8mb4_general_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'ONLY_FULL_GROUP_BY,STRICT_TRANS_TABLES,NO_ZERO_IN_DATE,NO_ZERO_DATE,ERROR_FOR_DIVISION_BY_ZERO,NO_ENGINE_SUBSTITUTION' */ ;
DELIMITER ;;
/*!50003 CREATE*/ /*!50017 DEFINER=`root`@`localhost`*/ /*!50003 TRIGGER `before_borrow_delete` BEFORE DELETE ON `borrow_records` FOR EACH ROW BEGIN UPDATE books SET 在库数量 = 在库数量 + 1 WHERE 索书号 = OLD.索书号 AND OLD.归还日期 IS NULL; END */;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = utf8mb4 */ ;
/*!50003 SET character_set_results = utf8mb4 */ ;
/*!50003 SET collation_connection  = utf8mb4_general_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'ONLY_FULL_GROUP_BY,STRICT_TRANS_TABLES,NO_ZERO_IN_DATE,NO_ZERO_DATE,ERROR_FOR_DIVISION_BY_ZERO,NO_ENGINE_SUBSTITUTION' */ ;
DELIMITER ;;
/*!50003 CREATE*/ /*!50017 DEFINER=`root`@`localhost`*/ /*!50003 TRIGGER `after_borrow_delete` AFTER DELETE ON `borrow_records` FOR EACH ROW BEGIN IF OLD.归还日期 IS NULL THEN UPDATE readers SET 当前借出数 = GREATEST(当前借出数 - 1, 0) WHERE 读者卡号 = OLD.读者卡号; END IF; IF OLD.归还日期 IS NOT NULL AND OLD.归还日期 > OLD.应还日期 THEN UPDATE readers SET 总超期次数 = GREATEST(总超期次数 - 1, 0) WHERE 读者卡号 = OLD.读者卡号; END IF; END */;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;

--
-- Table structure for table `categories`
--

DROP TABLE IF EXISTS `categories`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `categories` (
  `类别id` int NOT NULL AUTO_INCREMENT,
  `类别名称` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL,
  PRIMARY KEY (`类别id`),
  UNIQUE KEY `类别名称` (`类别名称`)
) ENGINE=InnoDB AUTO_INCREMENT=12 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `categories`
--

LOCK TABLES `categories` WRITE;
/*!40000 ALTER TABLE `categories` DISABLE KEYS */;
INSERT INTO `categories` VALUES (3,'历史传记'),(4,'教育教材'),(2,'文学小说'),(5,'科学技术'),(6,'艺术设计'),(1,'计算机科学');
/*!40000 ALTER TABLE `categories` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `delete_history`
--

DROP TABLE IF EXISTS `delete_history`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `delete_history` (
  `删除记录号` int NOT NULL AUTO_INCREMENT,
  `表名` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL,
  `记录ID` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL,
  `原始数据` json NOT NULL,
  `删除人` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `删除时间` datetime DEFAULT CURRENT_TIMESTAMP,
  `删除原因` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `是否已恢复` tinyint(1) DEFAULT '0',
  `恢复时间` datetime DEFAULT NULL,
  PRIMARY KEY (`删除记录号`),
  KEY `idx_表名` (`表名`),
  KEY `idx_删除时间` (`删除时间`),
  KEY `idx_是否已恢复` (`是否已恢复`)
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `delete_history`
--

LOCK TABLES `delete_history` WRITE;
/*!40000 ALTER TABLE `delete_history` DISABLE KEYS */;
INSERT INTO `delete_history` VALUES (1,'borrow_records','7','{\"状态\": \"借出中\", \"索书号\": \"N49/005\", \"借阅日期\": \"2026-04-13\", \"应还日期\": \"2026-05-13\", \"归还日期\": null, \"读者卡号\": \"R2023004\", \"借阅记录编号\": 7}',NULL,'2026-04-13 12:30:04','用户手动删除',1,'2026-04-13 12:30:10'),(2,'borrow_records','7','{\"状态\": \"借出中\", \"索书号\": \"N49/005\", \"借阅日期\": \"2026-04-13\", \"应还日期\": \"2026-05-13\", \"归还日期\": null, \"读者卡号\": \"R2023004\", \"借阅记录编号\": 7}',NULL,'2026-04-13 12:30:18','用户手动删除',0,NULL),(3,'categories','7','{\"类别id\": 7, \"类别名称\": \"商业经营\"}',NULL,'2026-04-13 13:44:15','用户手动删除',0,NULL);
/*!40000 ALTER TABLE `delete_history` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `fines`
--

DROP TABLE IF EXISTS `fines`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `fines` (
  `罚款记录号` int NOT NULL AUTO_INCREMENT,
  `借阅记录编号` int NOT NULL,
  `罚款金额` decimal(10,2) NOT NULL,
  PRIMARY KEY (`罚款记录号`),
  UNIQUE KEY `借阅记录编号` (`借阅记录编号`),
  CONSTRAINT `fines_ibfk_1` FOREIGN KEY (`借阅记录编号`) REFERENCES `borrow_records` (`借阅记录编号`),
  CONSTRAINT `fines_chk_1` CHECK ((`罚款金额` >= 0))
) ENGINE=InnoDB AUTO_INCREMENT=7 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `fines`
--

LOCK TABLES `fines` WRITE;
/*!40000 ALTER TABLE `fines` DISABLE KEYS */;
INSERT INTO `fines` VALUES (1,1,4.00),(2,2,5.00),(3,3,5.00),(4,4,5.00),(5,5,5.00),(6,6,5.00);
/*!40000 ALTER TABLE `fines` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `operation_logs`
--

DROP TABLE IF EXISTS `operation_logs`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `operation_logs` (
  `操作id` int NOT NULL AUTO_INCREMENT COMMENT '操作唯一标识',
  `操作时间` timestamp NULL DEFAULT CURRENT_TIMESTAMP COMMENT '操作执行时间',
  `操作人` varchar(50) DEFAULT 'AI' COMMENT '操作人，默认为AI',
  `操作类型` enum('INSERT','UPDATE','DELETE','SELECT') DEFAULT NULL COMMENT '操作类型',
  `表名` varchar(50) NOT NULL COMMENT '操作的表名',
  `原始SQL` varchar(2000) NOT NULL COMMENT '执行的SQL语句',
  `影响行数` int DEFAULT '0' COMMENT '受影响的行数',
  `是否成功` tinyint(1) DEFAULT '1' COMMENT '操作是否成功',
  `错误信息` varchar(500) DEFAULT NULL COMMENT '错误信息，成功时为空',
  `备注` varchar(500) DEFAULT NULL COMMENT '用户确认时输入的备注',
  PRIMARY KEY (`操作id`),
  KEY `idx_操作时间` (`操作时间`),
  KEY `idx_操作类型` (`操作类型`),
  KEY `idx_表名` (`表名`)
) ENGINE=InnoDB AUTO_INCREMENT=16 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='AI操作审计日志表';
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `operation_logs`
--

LOCK TABLES `operation_logs` WRITE;
/*!40000 ALTER TABLE `operation_logs` DISABLE KEYS */;
INSERT INTO `operation_logs` VALUES (1,'2026-04-13 05:43:58','AI','INSERT','categories','INSERT INTO categories (类别名称) VALUES (\'商业经营\')',1,1,NULL,'自然语言: 添加一个新的图书类别 商业经营\n用户备注: '),(2,'2026-04-13 05:45:17','AI','INSERT','categories','INSERT INTO categories (`类别名称`) VALUES (\'商业经管\')',1,1,NULL,'自然语言: 添加图书类别 商业经管\n用户备注: '),(3,'2026-04-13 05:46:15','AI','DELETE','categories','DELETE FROM categories WHERE `类别名称` = \'商业经营\'',1,1,NULL,'自然语言: 删除图书类别 商业经营\n用户备注: '),(4,'2026-04-13 05:46:57','AI','DELETE','categories','DELETE FROM categories WHERE `类别名称` = \'商业经营\'',1,1,NULL,'自然语言: 删除图书类别 商业经营\n用户备注: '),(5,'2026-04-13 05:48:13','AI','DELETE','unknown','DELETE FROM `books` WHERE `类别id` = (SELECT `类别id` FROM `categories` WHERE `类别名称` = \'商业经营\')',1,1,NULL,'自然语言: 删除图书类别 商业经营\n用户备注: '),(6,'2026-04-13 05:54:26','AI','DELETE','categories','DELETE FROM categories WHERE `类别名称` = \'商业经营\'',1,1,NULL,'自然语言: 删除图书类别 商业经营\n用户备注: '),(7,'2026-04-13 05:58:17','AI','DELETE','categories','DELETE FROM categories WHERE 类别id = 8',1,1,NULL,'自然语言: 测试删除分类商业经管\n用户备注: 测试'),(8,'2026-04-13 05:58:17','AI','DELETE','categories','DELETE FROM categories WHERE 类别id = 3',0,0,'SQL执行失败',NULL),(9,'2026-04-13 06:00:42','AI','INSERT','categories','INSERT INTO categories (`类别名称`) VALUES (\'商业经营\')',1,1,NULL,'自然语言: 添加图书的种类 商业经营\n用户备注: '),(10,'2026-04-13 06:01:13','AI','DELETE','categories','DELETE FROM categories WHERE `类别名称` = \'商业经营\'',1,1,NULL,'自然语言: 删除图书类别，商业经营\n用户备注: '),(11,'2026-04-13 06:02:09','AI','INSERT','categories','INSERT INTO categories (`类别名称`) VALUES (\'心理励志\')',1,1,NULL,'自然语言: 添加图书类型心理励志\n用户备注: '),(12,'2026-04-13 06:02:41','AI','DELETE','categories','DELETE FROM categories WHERE `类别名称` = \'心理励志\'',1,1,NULL,'自然语言: 删除图书类别，心理励志\n用户备注: '),(13,'2026-04-13 06:11:11','AI','INSERT','categories','INSERT INTO categories (`类别名称`) VALUES (\'生活健康\')',1,1,NULL,'自然语言: 添加图书类别 生活健康\n用户备注: '),(14,'2026-04-13 06:11:48','AI','DELETE','categories','DELETE FROM categories WHERE `类别名称` = \'心理健康\'',0,1,NULL,'自然语言: 删除图书类别，心理健康\n用户备注: '),(15,'2026-04-13 06:12:22','AI','DELETE','categories','DELETE FROM categories WHERE `类别名称` = \'生活健康\'',1,1,NULL,'自然语言: 删除图书类别生活健康\n用户备注: ');
/*!40000 ALTER TABLE `operation_logs` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `publishers`
--

DROP TABLE IF EXISTS `publishers`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `publishers` (
  `出版社号` int NOT NULL AUTO_INCREMENT,
  `名称` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL,
  `地址` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `联系电话` varchar(20) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  PRIMARY KEY (`出版社号`),
  UNIQUE KEY `名称` (`名称`)
) ENGINE=InnoDB AUTO_INCREMENT=7 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `publishers`
--

LOCK TABLES `publishers` WRITE;
/*!40000 ALTER TABLE `publishers` DISABLE KEYS */;
INSERT INTO `publishers` VALUES (1,'人民教育出版社','北京市海淀区中关村大街1号','010-12345678'),(2,'清华大学出版社','北京市海淀区清华园1号','010-23456789'),(3,'机械工业出版社','北京市西城区百万庄大街22号','010-34567890'),(4,'电子工业出版社','北京市万寿路173信箱','010-45678901'),(5,'商务印书馆','北京市王府井大街36号','010-56789012'),(6,'北京大学出版社','北京市海淀区颐和园路5号','010-67890123');
/*!40000 ALTER TABLE `publishers` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `readers`
--

DROP TABLE IF EXISTS `readers`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `readers` (
  `读者卡号` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL,
  `姓名` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL,
  `证件号` varchar(18) COLLATE utf8mb4_unicode_ci NOT NULL,
  `总借书次数` int DEFAULT '0',
  `当前借出数` int DEFAULT '0',
  `总超期次数` int DEFAULT '0',
  `上次借书时间` datetime DEFAULT NULL,
  PRIMARY KEY (`读者卡号`),
  UNIQUE KEY `证件号` (`证件号`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `readers`
--

LOCK TABLES `readers` WRITE;
/*!40000 ALTER TABLE `readers` DISABLE KEYS */;
INSERT INTO `readers` VALUES ('R2023001','张三','110101199001011234',2,2,0,'2026-04-13 16:09:21'),('R2023002','李四','110102199002022345',2,2,0,'2026-04-13 16:09:21'),('R2023003','王五','110105199003033456',2,2,0,'2026-04-13 16:09:21'),('R2023004','赵六','110106199004044567',4,2,0,'2026-04-13 16:09:21'),('R2023005','陈七','110107199005055678',2,2,0,'2026-04-13 16:09:21'),('R2023006','周八','110108199006066789',2,2,0,'2026-04-13 16:09:21');
/*!40000 ALTER TABLE `readers` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `renew_records`
--

DROP TABLE IF EXISTS `renew_records`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `renew_records` (
  `续借记录号` int NOT NULL AUTO_INCREMENT,
  `借阅记录编号` int NOT NULL,
  `续借次数` int DEFAULT '1',
  `原应还日期` date NOT NULL,
  `新应还日期` date NOT NULL,
  `续借时间` datetime DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`续借记录号`),
  KEY `idx_借阅记录` (`借阅记录编号`),
  KEY `idx_续借时间` (`续借时间`),
  CONSTRAINT `renew_records_ibfk_1` FOREIGN KEY (`借阅记录编号`) REFERENCES `borrow_records` (`借阅记录编号`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `renew_records`
--

LOCK TABLES `renew_records` WRITE;
/*!40000 ALTER TABLE `renew_records` DISABLE KEYS */;
/*!40000 ALTER TABLE `renew_records` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `undo_history`
--

DROP TABLE IF EXISTS `undo_history`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `undo_history` (
  `撤销id` int NOT NULL AUTO_INCREMENT COMMENT '撤销操作ID',
  `原操作id` int NOT NULL COMMENT '原操作ID',
  `撤销时间` timestamp NULL DEFAULT CURRENT_TIMESTAMP COMMENT '撤销执行时间',
  `撤销SQL` varchar(2000) NOT NULL COMMENT '用来恢复的反向SQL',
  `状态` enum('pending','executed','failed') DEFAULT 'pending' COMMENT '撤销状态',
  `错误信息` varchar(500) DEFAULT NULL COMMENT '撤销失败时的错误信息',
  PRIMARY KEY (`撤销id`),
  KEY `idx_原操作id` (`原操作id`),
  KEY `idx_撤销时间` (`撤销时间`),
  CONSTRAINT `undo_history_ibfk_1` FOREIGN KEY (`原操作id`) REFERENCES `operation_logs` (`操作id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='撤销历史表';
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `undo_history`
--

LOCK TABLES `undo_history` WRITE;
/*!40000 ALTER TABLE `undo_history` DISABLE KEYS */;
/*!40000 ALTER TABLE `undo_history` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Final view structure for view `book_info_view`
--

/*!50001 DROP VIEW IF EXISTS `book_info_view`*/;
/*!50001 SET @saved_cs_client          = @@character_set_client */;
/*!50001 SET @saved_cs_results         = @@character_set_results */;
/*!50001 SET @saved_col_connection     = @@collation_connection */;
/*!50001 SET character_set_client      = utf8mb4 */;
/*!50001 SET character_set_results     = utf8mb4 */;
/*!50001 SET collation_connection      = utf8mb4_general_ci */;
/*!50001 CREATE ALGORITHM=UNDEFINED */
/*!50013 DEFINER=`root`@`localhost` SQL SECURITY DEFINER */
/*!50001 VIEW `book_info_view` AS select `b`.`索书号` AS `索书号`,`b`.`书名` AS `书名`,`b`.`作者` AS `作者`,`p`.`名称` AS `出版社名称`,`c`.`类别名称` AS `类别名称`,`b`.`总数` AS `总数`,`b`.`在库数量` AS `在库数量` from ((`books` `b` join `publishers` `p` on((`b`.`出版社` = `p`.`出版社号`))) join `categories` `c` on((`b`.`类别id` = `c`.`类别id`))) */;
/*!50001 SET character_set_client      = @saved_cs_client */;
/*!50001 SET character_set_results     = @saved_cs_results */;
/*!50001 SET collation_connection      = @saved_col_connection */;

--
-- Final view structure for view `borrow_info_view`
--

/*!50001 DROP VIEW IF EXISTS `borrow_info_view`*/;
/*!50001 SET @saved_cs_client          = @@character_set_client */;
/*!50001 SET @saved_cs_results         = @@character_set_results */;
/*!50001 SET @saved_col_connection     = @@collation_connection */;
/*!50001 SET character_set_client      = utf8mb4 */;
/*!50001 SET character_set_results     = utf8mb4 */;
/*!50001 SET collation_connection      = utf8mb4_general_ci */;
/*!50001 CREATE ALGORITHM=UNDEFINED */
/*!50013 DEFINER=`root`@`localhost` SQL SECURITY DEFINER */
/*!50001 VIEW `borrow_info_view` AS select `br`.`借阅记录编号` AS `借阅记录编号`,`r`.`读者卡号` AS `读者卡号`,`r`.`姓名` AS `读者姓名`,`b`.`索书号` AS `索书号`,`b`.`书名` AS `书名`,`br`.`借阅日期` AS `借阅日期`,`br`.`应还日期` AS `应还日期`,`br`.`归还日期` AS `归还日期`,(case when (`br`.`归还日期` is null) then '未归还' when (`br`.`归还日期` > `br`.`应还日期`) then '已超期归还' else '已按时归还' end) AS `借阅状态`,(case when ((`br`.`归还日期` is null) and (curdate() > `br`.`应还日期`)) then ((to_days(curdate()) - to_days(`br`.`应还日期`)) * 1.00) when (`br`.`归还日期` > `br`.`应还日期`) then ((to_days(`br`.`归还日期`) - to_days(`br`.`应还日期`)) * 1.00) else 0 end) AS `预计罚款` from ((`borrow_records` `br` join `readers` `r` on((`br`.`读者卡号` = `r`.`读者卡号`))) join `books` `b` on((`br`.`索书号` = `b`.`索书号`))) */;
/*!50001 SET character_set_client      = @saved_cs_client */;
/*!50001 SET character_set_results     = @saved_cs_results */;
/*!50001 SET collation_connection      = @saved_col_connection */;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2026-04-13 16:28:01
