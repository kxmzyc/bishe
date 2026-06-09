package com.bishefactory.generated.backend.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableField;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableLogic;
import com.baomidou.mybatisplus.annotation.TableName;
import java.time.LocalDate;
import java.time.LocalDateTime;

/**
 * 学生表，维护学生学籍和班级归属信息
 */
@TableName("student")
public class Student {

    /**
     * 主键ID，学生唯一标识
     */
    @TableId(value = "id", type = IdType.AUTO)
    private Long id;

    /**
     * 用户ID，关联sys_user.id，用于学生登录系统
     */
    @TableField("user_id")
    private Long userId;

    /**
     * 班级ID，关联class_info.id，表示学生所属班级
     */
    @TableField("class_id")
    private Long classId;

    /**
     * 学号，全校唯一，是学生业务身份标识
     */
    @TableField("student_no")
    private String studentNo;

    /**
     * 学生姓名，用于成绩登记和查询展示
     */
    @TableField("student_name")
    private String studentName;

    /**
     * 性别：0-未知，1-男，2-女
     */
    @TableField("gender")
    private Integer gender;

    /**
     * 出生日期，用于学生档案管理
     */
    @TableField("birthday")
    private LocalDate birthday;

    /**
     * 身份证号，可为空，需在应用层脱敏展示
     */
    @TableField("id_card_no")
    private String idCardNo;

    /**
     * 入学日期，用于学籍管理
     */
    @TableField("enrollment_date")
    private LocalDate enrollmentDate;

    /**
     * 毕业日期，未毕业学生为空
     */
    @TableField("graduation_date")
    private LocalDate graduationDate;

    /**
     * 学籍状态：0-休学，1-在读，2-毕业，3-退学
     */
    @TableField("student_status")
    private Integer studentStatus;

    /**
     * 创建时间，记录学生数据创建时间
     */
    @TableField("create_time")
    private LocalDateTime createTime;

    /**
     * 更新时间，记录学生数据最后修改时间
     */
    @TableField("update_time")
    private LocalDateTime updateTime;

    /**
     * 逻辑删除标识：0-未删除，1-已删除
     */
    @TableField("is_deleted")
    @TableLogic
    private Integer isDeleted;

    public Long getId() {
        return id;
    }

    public void setId(Long id) {
        this.id = id;
    }

    public Long getUserId() {
        return userId;
    }

    public void setUserId(Long userId) {
        this.userId = userId;
    }

    public Long getClassId() {
        return classId;
    }

    public void setClassId(Long classId) {
        this.classId = classId;
    }

    public String getStudentNo() {
        return studentNo;
    }

    public void setStudentNo(String studentNo) {
        this.studentNo = studentNo;
    }

    public String getStudentName() {
        return studentName;
    }

    public void setStudentName(String studentName) {
        this.studentName = studentName;
    }

    public Integer getGender() {
        return gender;
    }

    public void setGender(Integer gender) {
        this.gender = gender;
    }

    public LocalDate getBirthday() {
        return birthday;
    }

    public void setBirthday(LocalDate birthday) {
        this.birthday = birthday;
    }

    public String getIdCardNo() {
        return idCardNo;
    }

    public void setIdCardNo(String idCardNo) {
        this.idCardNo = idCardNo;
    }

    public LocalDate getEnrollmentDate() {
        return enrollmentDate;
    }

    public void setEnrollmentDate(LocalDate enrollmentDate) {
        this.enrollmentDate = enrollmentDate;
    }

    public LocalDate getGraduationDate() {
        return graduationDate;
    }

    public void setGraduationDate(LocalDate graduationDate) {
        this.graduationDate = graduationDate;
    }

    public Integer getStudentStatus() {
        return studentStatus;
    }

    public void setStudentStatus(Integer studentStatus) {
        this.studentStatus = studentStatus;
    }

    public LocalDateTime getCreateTime() {
        return createTime;
    }

    public void setCreateTime(LocalDateTime createTime) {
        this.createTime = createTime;
    }

    public LocalDateTime getUpdateTime() {
        return updateTime;
    }

    public void setUpdateTime(LocalDateTime updateTime) {
        this.updateTime = updateTime;
    }

    public Integer getIsDeleted() {
        return isDeleted;
    }

    public void setIsDeleted(Integer isDeleted) {
        this.isDeleted = isDeleted;
    }

}
