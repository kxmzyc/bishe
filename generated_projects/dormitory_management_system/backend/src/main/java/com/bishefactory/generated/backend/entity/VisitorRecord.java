package com.bishefactory.generated.backend.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableField;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableLogic;
import com.baomidou.mybatisplus.annotation.TableName;
import java.time.LocalDateTime;

/**
 * 访客登记表，记录外来人员进出宿舍楼情况
 */
@TableName("visitor_record")
public class VisitorRecord {

    /**
     * 主键ID，访客登记记录唯一标识
     */
    @TableId(value = "id", type = IdType.AUTO)
    private Long id;

    /**
     * 访客姓名
     */
    @TableField("visitor_name")
    private String visitorName;

    /**
     * 访客联系电话
     */
    @TableField("visitor_phone")
    private String visitorPhone;

    /**
     * 访客身份证号，用于门禁实名登记，展示时应脱敏
     */
    @TableField("visitor_id_card_no")
    private String visitorIdCardNo;

    /**
     * 被访学生ID，关联student表主键
     */
    @TableField("student_id")
    private Long studentId;

    /**
     * 访问宿舍楼ID，关联dorm_building表主键
     */
    @TableField("building_id")
    private Long buildingId;

    /**
     * 访问事由，例如探亲、送物品、维修协助
     */
    @TableField("visit_reason")
    private String visitReason;

    /**
     * 进入时间
     */
    @TableField("enter_time")
    private LocalDateTime enterTime;

    /**
     * 离开时间，未离开时为空
     */
    @TableField("leave_time")
    private LocalDateTime leaveTime;

    /**
     * 登记人员用户ID，关联sys_user表主键
     */
    @TableField("register_user_id")
    private Long registerUserId;

    /**
     * 访问状态：1已进入，2已离开，3拒绝进入
     */
    @TableField("status")
    private Integer status;

    /**
     * 创建时间，记录访客登记时间
     */
    @TableField("create_time")
    private LocalDateTime createTime;

    /**
     * 更新时间，记录访客记录最后一次修改时间
     */
    @TableField("update_time")
    private LocalDateTime updateTime;

    /**
     * 逻辑删除标识：0未删除，1已删除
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

    public String getVisitorName() {
        return visitorName;
    }

    public void setVisitorName(String visitorName) {
        this.visitorName = visitorName;
    }

    public String getVisitorPhone() {
        return visitorPhone;
    }

    public void setVisitorPhone(String visitorPhone) {
        this.visitorPhone = visitorPhone;
    }

    public String getVisitorIdCardNo() {
        return visitorIdCardNo;
    }

    public void setVisitorIdCardNo(String visitorIdCardNo) {
        this.visitorIdCardNo = visitorIdCardNo;
    }

    public Long getStudentId() {
        return studentId;
    }

    public void setStudentId(Long studentId) {
        this.studentId = studentId;
    }

    public Long getBuildingId() {
        return buildingId;
    }

    public void setBuildingId(Long buildingId) {
        this.buildingId = buildingId;
    }

    public String getVisitReason() {
        return visitReason;
    }

    public void setVisitReason(String visitReason) {
        this.visitReason = visitReason;
    }

    public LocalDateTime getEnterTime() {
        return enterTime;
    }

    public void setEnterTime(LocalDateTime enterTime) {
        this.enterTime = enterTime;
    }

    public LocalDateTime getLeaveTime() {
        return leaveTime;
    }

    public void setLeaveTime(LocalDateTime leaveTime) {
        this.leaveTime = leaveTime;
    }

    public Long getRegisterUserId() {
        return registerUserId;
    }

    public void setRegisterUserId(Long registerUserId) {
        this.registerUserId = registerUserId;
    }

    public Integer getStatus() {
        return status;
    }

    public void setStatus(Integer status) {
        this.status = status;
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
