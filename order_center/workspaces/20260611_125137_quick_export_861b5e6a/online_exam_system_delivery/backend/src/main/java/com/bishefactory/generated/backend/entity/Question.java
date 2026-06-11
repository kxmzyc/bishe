package com.bishefactory.generated.backend.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableField;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableLogic;
import com.baomidou.mybatisplus.annotation.TableName;
import java.math.BigDecimal;
import java.time.LocalDateTime;

/**
 * 题库题目表，存储各科目的题干、答案、难度和题型信息
 */
@TableName("question")
public class Question {

    /**
     * 题目主键ID，自增唯一标识
     */
    @TableId(value = "id", type = IdType.AUTO)
    private Long id;

    /**
     * 所属科目ID，关联subject.id
     */
    @TableField("subject_id")
    private Long subjectId;

    /**
     * 出题人用户ID，关联sys_user.id
     */
    @TableField("creator_id")
    private Long creatorId;

    /**
     * 题型：1单选题，2多选题，3判断题，4填空题，5简答题
     */
    @TableField("question_type")
    private Integer questionType;

    /**
     * 难度等级：1简单，2中等，3困难
     */
    @TableField("difficulty")
    private Integer difficulty;

    /**
     * 题干内容，存储题目的完整描述
     */
    @TableField("title")
    private String title;

    /**
     * 题目解析，用于考试结束后查看答案说明
     */
    @TableField("analysis")
    private String analysis;

    /**
     * 标准答案文本，主观题、判断题、填空题可直接使用；选择题可存储正确选项标识
     */
    @TableField("answer_text")
    private String answerText;

    /**
     * 题目默认分值，组卷时可被试卷题目分值覆盖
     */
    @TableField("score")
    private BigDecimal score;

    /**
     * 题目状态：0停用，1启用
     */
    @TableField("status")
    private Integer status;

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

    public Integer getQuestionType() {
        return questionType;
    }

    public void setQuestionType(Integer questionType) {
        this.questionType = questionType;
    }

    public Integer getDifficulty() {
        return difficulty;
    }

    public void setDifficulty(Integer difficulty) {
        this.difficulty = difficulty;
    }

    public String getTitle() {
        return title;
    }

    public void setTitle(String title) {
        this.title = title;
    }

    public String getAnalysis() {
        return analysis;
    }

    public void setAnalysis(String analysis) {
        this.analysis = analysis;
    }

    public String getAnswerText() {
        return answerText;
    }

    public void setAnswerText(String answerText) {
        this.answerText = answerText;
    }

    public BigDecimal getScore() {
        return score;
    }

    public void setScore(BigDecimal score) {
        this.score = score;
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
