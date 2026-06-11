package com.bishefactory.generated.backend.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableField;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableLogic;
import com.baomidou.mybatisplus.annotation.TableName;
import java.math.BigDecimal;
import java.time.LocalDateTime;

/**
 * 学生答题记录表，存储每道题的作答内容、得分和判题状态
 */
@TableName("answer_record")
public class AnswerRecord {

    /**
     * 答题记录主键ID，自增唯一标识
     */
    @TableId(value = "id", type = IdType.AUTO)
    private Long id;

    /**
     * 考试记录ID，关联exam_record.id
     */
    @TableField("exam_record_id")
    private Long examRecordId;

    /**
     * 考试ID，冗余关联exam.id，便于按考试快速统计答题情况
     */
    @TableField("exam_id")
    private Long examId;

    /**
     * 学生用户ID，冗余关联sys_user.id，便于查询学生答题明细
     */
    @TableField("student_id")
    private Long studentId;

    /**
     * 题目ID，关联question.id
     */
    @TableField("question_id")
    private Long questionId;

    /**
     * 答题时题型快照：1单选题，2多选题，3判断题，4填空题，5简答题
     */
    @TableField("question_type")
    private Integer questionType;

    /**
     * 学生作答内容，选择题存储选项标识，主观题存储文本答案
     */
    @TableField("answer_content")
    private String answerContent;

    /**
     * 标准答案快照，用于考试结束后判分和复核
     */
    @TableField("standard_answer")
    private String standardAnswer;

    /**
     * 本题满分，来源于试卷题目分值快照
     */
    @TableField("question_score")
    private BigDecimal questionScore;

    /**
     * 学生本题实际得分
     */
    @TableField("get_score")
    private BigDecimal getScore;

    /**
     * 是否答对：0错误，1正确，主观题未批阅时可为空
     */
    @TableField("is_correct")
    private Integer isCorrect;

    /**
     * 判题状态：0未判题，1系统已判题，2教师已批阅
     */
    @TableField("judge_status")
    private Integer judgeStatus;

    /**
     * 教师批阅评语，主要用于主观题反馈
     */
    @TableField("teacher_comment")
    private String teacherComment;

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

    public Long getExamRecordId() {
        return examRecordId;
    }

    public void setExamRecordId(Long examRecordId) {
        this.examRecordId = examRecordId;
    }

    public Long getExamId() {
        return examId;
    }

    public void setExamId(Long examId) {
        this.examId = examId;
    }

    public Long getStudentId() {
        return studentId;
    }

    public void setStudentId(Long studentId) {
        this.studentId = studentId;
    }

    public Long getQuestionId() {
        return questionId;
    }

    public void setQuestionId(Long questionId) {
        this.questionId = questionId;
    }

    public Integer getQuestionType() {
        return questionType;
    }

    public void setQuestionType(Integer questionType) {
        this.questionType = questionType;
    }

    public String getAnswerContent() {
        return answerContent;
    }

    public void setAnswerContent(String answerContent) {
        this.answerContent = answerContent;
    }

    public String getStandardAnswer() {
        return standardAnswer;
    }

    public void setStandardAnswer(String standardAnswer) {
        this.standardAnswer = standardAnswer;
    }

    public BigDecimal getQuestionScore() {
        return questionScore;
    }

    public void setQuestionScore(BigDecimal questionScore) {
        this.questionScore = questionScore;
    }

    public BigDecimal getGetScore() {
        return getScore;
    }

    public void setGetScore(BigDecimal getScore) {
        this.getScore = getScore;
    }

    public Integer getIsCorrect() {
        return isCorrect;
    }

    public void setIsCorrect(Integer isCorrect) {
        this.isCorrect = isCorrect;
    }

    public Integer getJudgeStatus() {
        return judgeStatus;
    }

    public void setJudgeStatus(Integer judgeStatus) {
        this.judgeStatus = judgeStatus;
    }

    public String getTeacherComment() {
        return teacherComment;
    }

    public void setTeacherComment(String teacherComment) {
        this.teacherComment = teacherComment;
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
