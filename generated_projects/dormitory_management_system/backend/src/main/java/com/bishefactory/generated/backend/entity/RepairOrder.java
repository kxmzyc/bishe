package com.bishefactory.generated.backend.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableField;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableLogic;
import com.baomidou.mybatisplus.annotation.TableName;
import java.time.LocalDateTime;

/**
 * 报修工单表，记录宿舍设施报修、处理和完成情况
 */
@TableName("repair_order")
public class RepairOrder {

    /**
     * 主键ID，报修工单唯一标识
     */
    @TableId(value = "id", type = IdType.AUTO)
    private Long id;

    /**
     * 报修单号，系统生成，业务唯一
     */
    @TableField("order_no")
    private String orderNo;

    /**
     * 报修学生ID，关联student表主键，宿管代报时也可为空
     */
    @TableField("student_id")
    private Long studentId;

    /**
     * 报修所属宿舍楼ID，关联dorm_building表主键
     */
    @TableField("building_id")
    private Long buildingId;

    /**
     * 报修所属房间ID，关联dorm_room表主键
     */
    @TableField("room_id")
    private Long roomId;

    /**
     * 报修类型：1水电，2门窗，3家具，4网络，5其他
     */
    @TableField("repair_type")
    private Integer repairType;

    /**
     * 报修标题，简要描述问题
     */
    @TableField("title")
    private String title;

    /**
     * 报修详细内容，说明故障现象和位置
     */
    @TableField("content")
    private String content;

    /**
     * 联系人姓名
     */
    @TableField("contact_name")
    private String contactName;

    /**
     * 联系人电话
     */
    @TableField("contact_phone")
    private String contactPhone;

    /**
     * 工单状态：1待受理，2处理中，3已完成，4已取消
     */
    @TableField("status")
    private Integer status;

    /**
     * 处理人员用户ID，关联sys_user表主键
     */
    @TableField("handler_user_id")
    private Long handlerUserId;

    /**
     * 处理结果说明，完成维修时填写
     */
    @TableField("handle_result")
    private String handleResult;

    /**
     * 维修完成时间
     */
    @TableField("finish_time")
    private LocalDateTime finishTime;

    /**
     * 创建时间，记录报修提交时间
     */
    @TableField("create_time")
    private LocalDateTime createTime;

    /**
     * 更新时间，记录工单最后一次修改时间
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

    public String getOrderNo() {
        return orderNo;
    }

    public void setOrderNo(String orderNo) {
        this.orderNo = orderNo;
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

    public Integer getRepairType() {
        return repairType;
    }

    public void setRepairType(Integer repairType) {
        this.repairType = repairType;
    }

    public String getTitle() {
        return title;
    }

    public void setTitle(String title) {
        this.title = title;
    }

    public String getContent() {
        return content;
    }

    public void setContent(String content) {
        this.content = content;
    }

    public String getContactName() {
        return contactName;
    }

    public void setContactName(String contactName) {
        this.contactName = contactName;
    }

    public String getContactPhone() {
        return contactPhone;
    }

    public void setContactPhone(String contactPhone) {
        this.contactPhone = contactPhone;
    }

    public Integer getStatus() {
        return status;
    }

    public void setStatus(Integer status) {
        this.status = status;
    }

    public Long getHandlerUserId() {
        return handlerUserId;
    }

    public void setHandlerUserId(Long handlerUserId) {
        this.handlerUserId = handlerUserId;
    }

    public String getHandleResult() {
        return handleResult;
    }

    public void setHandleResult(String handleResult) {
        this.handleResult = handleResult;
    }

    public LocalDateTime getFinishTime() {
        return finishTime;
    }

    public void setFinishTime(LocalDateTime finishTime) {
        this.finishTime = finishTime;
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
