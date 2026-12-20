CREATE DATABASE IF NOT EXISTS student_attendance
  CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE student_attendance;

CREATE TABLE IF NOT EXISTS students (
  student_id     VARCHAR(20)  NOT NULL PRIMARY KEY,
  name           VARCHAR(150) NOT NULL,
  section        VARCHAR(50)  NOT NULL,
  photo_filename VARCHAR(255) NULL,
  created_at     TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX idx_students_name (name),
  INDEX idx_students_section (section)
);

-- One attendance record = student_id, name, section, status, timestamp.
-- (student_id, timestamp) identifies a record. `seq` is an internal counter only used to
-- order scans that happen in the same second; it is never part of a record.
CREATE TABLE IF NOT EXISTS attendance (
  seq        INT          NOT NULL AUTO_INCREMENT UNIQUE,
  student_id VARCHAR(20)  NOT NULL,
  name       VARCHAR(150) NOT NULL,
  section    VARCHAR(50)  NOT NULL,
  status     ENUM('Present','Late','Absent','Excused') NOT NULL DEFAULT 'Present',
  timestamp  DATETIME     NOT NULL,
  PRIMARY KEY (student_id, timestamp),
  INDEX idx_attendance_timestamp (timestamp),
  INDEX idx_attendance_status (status),
  CONSTRAINT fk_attendance_student FOREIGN KEY (student_id)
    REFERENCES students(student_id) ON UPDATE CASCADE ON DELETE CASCADE
);
