package com.bishefactory.generated.backend.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableField;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableLogic;
import com.baomidou.mybatisplus.annotation.TableName;
import java.time.LocalDateTime;

/**
 * 宿舍楼表，存储宿舍楼基础信息和负责宿管
 */
@TableName("dorm_building")
public class DormBuilding {

    /**
     * 主键ID，宿舍楼唯一标识
     */
    @TableId(value = "id", type = IdType.AUTO)
    private Long id;

    /**
     * 宿舍楼编号，例如A01、B02，系统内唯一
     */
    @TableField("building_no")
    private String buildingNo;

    /**
     * 宿舍楼名称，例如一号男生公寓
     */
    @TableField("building_name")
    private String buildingName;

    /**
     * 住宿性别类型：1男生宿舍，2女生宿舍，3混合宿舍
     */
    @TableField("gender_type")
    private Integer genderType;

    /**
     * 楼层总数
     */
    @TableField("floor_count")
    private Integer floorCount;

    /**
     * 宿舍楼详细地址或校区位置描述
     */
    @TableField("address")
    private String address;

    /**
     * 负责宿管用户ID，关联sys_user表主键
     */
    @TableField("manager_user_id")
    private Long managerUserId;

    /**
     * 宿舍楼状态：0停用，1启用，2维修中
     */
    @TableField("status")
    private Integer status;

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

    public String getBuildingNo() {
        return buildingNo;
    }

    public void setBuildingNo(String buildingNo) {
        this.buildingNo = buildingNo;
    }

    public String getBuildingName() {
        return buildingName;
    }

    public void setBuildingName(String buildingName) {
        this.buildingName = buildingName;
    }

    public Integer getGenderType() {
        return genderType;
    }

    public void setGenderType(Integer genderType) {
        this.genderType = genderType;
    }

    public Integer getFloorCount() {
        return floorCount;
    }

    public void setFloorCount(Integer floorCount) {
        this.floorCount = floorCount;
    }

    public String getAddress() {
        return address;
    }

    public void setAddress(String address) {
        this.address = address;
    }

    public Long getManagerUserId() {
        return managerUserId;
    }

    public void setManagerUserId(Long managerUserId) {
        this.managerUserId = managerUserId;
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
