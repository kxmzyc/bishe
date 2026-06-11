package com.bishefactory.generated.backend.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableField;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableLogic;
import com.baomidou.mybatisplus.annotation.TableName;
import java.math.BigDecimal;
import java.time.LocalDateTime;

/**
 * 考试试卷表，存储试卷基本信息、总分、及格分和状态
 */
@TableName("exam_paper")
public class ExamPaper {

    /**
     * 试卷主键ID，自增唯一标识
     */
    @TableId(value = "id", type = IdType.AUTO)
    private Long id;

    /**
     * 试卷名称，例如Java程序设计期末考试A卷
     */
    @TableField("paper_name")
    private String paperName;

    /**
     * 所属科目ID，关联subject.id
     */
    @TableField("subject_id")
    private Long subjectId;

    /**
     * 创建试卷的教师或管理员ID，关联sys_user.id
     */
    @TableField("creator_id")
    private Long creatorId;

    /**
     * 试卷总分，由试卷题目分值汇总得到
     */
    @TableField("total_score")
    private BigDecimal totalScore;

    /**
     * 及格分数，用于成绩判定
     */
    @TableField("pass_score")
    private BigDecimal passScore;

    /**
     * 试卷题目数量，由试卷题目关联记录统计得到
     */
    @TableField("question_count")
    private Integer questionCount;

    /**
     * 试卷类型：1固定试卷，2随机试卷
     */
    @TableField("paper_type")
    private Integer paperType;

    /**
     * 试卷状态：0停用，1启用
     */
    @TableField("status")
    private Integer status;

    /**
     * 试卷说明，用于描述适用范围和组卷规则
     */
    @TableField("description")
    private String description;

    /**
     * 创建时间，记录数据首次写入时间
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

    public String getPaperName() {
        return paperName;
    }

    public void setPaperName(String paperName) {
        this.paperName = paperName;
    }

    public Long getSubjectId() {
        return subjectId;
    }

    public void setSubjectId(Long subjectId) {
        this.subjectId = subjectId;
    }

    public Long getCreatorId() {
        return creatorId;
    }

    public void setCreatorId(Long creatorId) {
        this.creatorId = creatorId;
    }

    public BigDecimal getTotalScore() {
        return totalScore;
    }

    public void setTotalScore(BigDecimal totalScore) {
        this.totalScore = totalScore;
    }

    public BigDecimal getPassScore() {
        return passScore;
    }

    public void setPassScore(BigDecimal passScore) {
        this.passScore = passScore;
    }

    public Integer getQuestionCount() {
        return questionCount;
    }

    public void setQuestionCount(Integer questionCount) {
        this.questionCount = questionCount;
    }

    public Integer getPaperType() {
        return paperType;
    }

    public void setPaperType(Integer paperType) {
        this.paperType = paperType;
    }

    public Integer getStatus() {
        return status;
    }

    public void setStatus(Integer status) {
        this.status = status;
    }

    public String getDescription() {
        return description;
    }

    public void setDescription(String description) {
        this.description = description;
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
