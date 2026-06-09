package com.bishefactory.generated.backend.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableField;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableLogic;
import com.baomidou.mybatisplus.annotation.TableName;
import java.time.LocalDateTime;

/**
 * 住宿记录表，记录学生入住、退宿和调宿历史
 */
@TableName("accommodation_record")
public class AccommodationRecord {

    /**
     * 主键ID，住宿记录唯一标识
     */
    @TableId(value = "id", type = IdType.AUTO)
    private Long id;

    /**
     * 学生ID，关联student表主键
     */
    @TableField("student_id")
    private Long studentId;

    /**
     * 宿舍楼ID，冗余保存便于查询，关联dorm_building表主键
     */
    @TableField("building_id")
    private Long buildingId;

    /**
     * 房间ID，关联dorm_room表主键
     */
    @TableField("room_id")
    private Long roomId;

    /**
     * 床位ID，关联dorm_bed表主键
     */
    @TableField("bed_id")
    private Long bedId;

    /**
     * 住宿状态：1在住，2已退宿，3调宿中
     */
    @TableField("status")
    private Integer status;

    /**
     * 办理人员用户ID，关联sys_user表主键
     */
    @TableField("operator_user_id")
    private Long operatorUserId;

    /**
     * 住宿记录备注，例如调宿原因、特殊说明
     */
    @TableField("remark")
    private String remark;

    /**
     * 创建时间，记录数据首次入库时间
     */
    @TableField("create_time")
    private LocalDateTime createTime;

    /**
     * 更新时间，记录数据最后一次修改时间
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

    public Long getRoomId() {
        return roomId;
    }

    public void setRoomId(Long roomId) {
        this.roomId = roomId;
    }

    public Long getBedId() {
        return bedId;
    }

    public void setBedId(Long bedId) {
        this.bedId = bedId;
    }

    public Integer getStatus() {
        return status;
    }

    public void setStatus(Integer status) {
        this.status = status;
    }

    public Long getOperatorUserId() {
        return operatorUserId;
    }

    public void setOperatorUserId(Long operatorUserId) {
        this.operatorUserId = operatorUserId;
    }

    public String getRemark() {
        return remark;
    }

    public void setRemark(String remark) {
        this.remark = remark;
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
