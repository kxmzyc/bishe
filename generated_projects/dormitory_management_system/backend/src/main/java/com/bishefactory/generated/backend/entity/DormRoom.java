package com.bishefactory.generated.backend.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableField;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableLogic;
import com.baomidou.mybatisplus.annotation.TableName;
import java.math.BigDecimal;
import java.time.LocalDateTime;

/**
 * 宿舍房间表，存储每栋宿舍楼下的房间信息
 */
@TableName("dorm_room")
public class DormRoom {

    /**
     * 主键ID，宿舍房间唯一标识
     */
    @TableId(value = "id", type = IdType.AUTO)
    private Long id;

    /**
     * 所属宿舍楼ID，关联dorm_building表主键
     */
    @TableField("building_id")
    private Long buildingId;

    /**
     * 房间号，例如101、602
     */
    @TableField("room_no")
    private String roomNo;

    /**
     * 所在楼层
     */
    @TableField("floor_no")
    private Integer floorNo;

    /**
     * 房间类型：1四人间，2六人间，3八人间，4其他
     */
    @TableField("room_type")
    private Integer roomType;

    /**
     * 房间床位容量，表示该房间最多可住人数
     */
    @TableField("capacity")
    private Integer capacity;

    /**
     * 已入住人数，便于快速统计，实际以床位入住记录为准
     */
    @TableField("occupied_count")
    private Integer occupiedCount;

    /**
     * 月住宿费标准，单位元
     */
    @TableField("monthly_fee")
    private BigDecimal monthlyFee;

    /**
     * 房间状态：0停用，1可用，2已满，3维修中
     */
    @TableField("status")
    private Integer status;

    /**
     * 房间备注，例如朝向、设施说明等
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

    public Long getBuildingId() {
        return buildingId;
    }

    public void setBuildingId(Long buildingId) {
        this.buildingId = buildingId;
    }

    public String getRoomNo() {
        return roomNo;
    }

    public void setRoomNo(String roomNo) {
        this.roomNo = roomNo;
    }

    public Integer getFloorNo() {
        return floorNo;
    }

    public void setFloorNo(Integer floorNo) {
        this.floorNo = floorNo;
    }

    public Integer getRoomType() {
        return roomType;
    }

    public void setRoomType(Integer roomType) {
        this.roomType = roomType;
    }

    public Integer getCapacity() {
        return capacity;
    }

    public void setCapacity(Integer capacity) {
        this.capacity = capacity;
    }

    public Integer getOccupiedCount() {
        return occupiedCount;
    }

    public void setOccupiedCount(Integer occupiedCount) {
        this.occupiedCount = occupiedCount;
    }

    public BigDecimal getMonthlyFee() {
        return monthlyFee;
    }

    public void setMonthlyFee(BigDecimal monthlyFee) {
        this.monthlyFee = monthlyFee;
    }

    public Integer getStatus() {
        return status;
    }

    public void setStatus(Integer status) {
        this.status = status;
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
