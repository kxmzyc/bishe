from __future__ import annotations

import json
import argparse
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from jinja2 import Template

from .backend_scaffold import GENERATED_DIR


ROOT_PACKAGE = "com.bishefactory.generated.backend"
FEATURE_SLUG = "paper-composition-validation"
PROJECT_SLUG = "online_exam_system"
SUPPORTED_FEATURES = {
    "paper-composition-validation",
    "exam-lifecycle-states",
    "score-dashboard",
}


@dataclass(frozen=True)
class FeaturePlan:
    project_slug: str
    feature_slug: str
    api_focus: str
    frontend_page: str
    acceptance_check: str
    feature: str


def read_feature_plan(feature_dir: Path) -> FeaturePlan:
    data = json.loads((feature_dir / "feature-plan.json").read_text(encoding="utf-8-sig"))
    backend_plan = (feature_dir / "backend-plan.md").read_text(encoding="utf-8-sig")
    frontend_plan = (feature_dir / "frontend-plan.md").read_text(encoding="utf-8-sig")
    return FeaturePlan(
        project_slug=str(data["project_slug"]),
        feature_slug=str(data["slug"]),
        api_focus=str(data.get("api_focus") or _extract_first_bullet(backend_plan, "API Focus")),
        frontend_page=str(data.get("frontend_page") or _extract_first_bullet(frontend_plan, "Page Focus")),
        acceptance_check=str(data.get("acceptance_check") or ""),
        feature=str(data.get("feature") or ""),
    )


def _extract_first_bullet(text: str, heading: str) -> str:
    in_section = False
    for line in text.splitlines():
        if line.strip() == f"## {heading}":
            in_section = True
            continue
        if in_section and line.startswith("## "):
            break
        if in_section and line.strip().startswith("- "):
            return line.strip()[2:].strip("` ")
    return ""


def render(template: str, context: dict[str, Any]) -> str:
    return Template(template, trim_blocks=True, lstrip_blocks=True).render(**context).rstrip() + "\n"


def render_vue(template: str, context: dict[str, Any]) -> str:
    return Template(
        template,
        trim_blocks=True,
        lstrip_blocks=True,
        variable_start_string="[[",
        variable_end_string="]]",
    ).render(**context).rstrip() + "\n"


def write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def pascalize(value: str) -> str:
    parts = [part for part in re.split(r"[^a-zA-Z0-9]+", value) if part]
    return "".join(part[:1].upper() + part[1:] for part in parts) or "BusinessFeature"


def camelize(value: str) -> str:
    pascal = pascalize(value)
    return pascal[:1].lower() + pascal[1:]


def api_module_name(feature_slug: str) -> str:
    return re.sub(r"[^a-zA-Z0-9]+", "_", feature_slug).strip("_").lower() or "business_feature"


def parse_api_focus(api_focus: str) -> dict[str, Any]:
    text = (api_focus or "POST /api/business-feature/execute").strip("` ")
    parts = text.split(maxsplit=1)
    if len(parts) == 2 and parts[0].upper() in {"GET", "POST", "PUT", "DELETE"}:
        method = parts[0].upper()
        path = parts[1].strip()
    else:
        method = "POST"
        path = text
    if not path.startswith("/"):
        path = "/" + path
    if path.startswith("/api/"):
        frontend_path = path[4:]
        spring_path = path[4:]
    elif path == "/api":
        frontend_path = "/"
        spring_path = "/"
    else:
        frontend_path = path
        spring_path = path
    path_variables = re.findall(r"\{([a-zA-Z_][a-zA-Z0-9_]*)\}", spring_path)
    return {
        "method": method,
        "spring_path": spring_path,
        "frontend_path": frontend_path,
        "path_variables": path_variables,
        "has_path_variables": bool(path_variables),
        "has_request_body": method in {"POST", "PUT"},
    }


def ensure_contains(path: Path, needle: str, insertion: str, anchor: str) -> None:
    text = path.read_text(encoding="utf-8-sig")
    if needle in text:
        return
    if anchor not in text:
        raise ValueError(f"Cannot inject into {path}: missing anchor {anchor!r}")
    path.write_text(text.replace(anchor, insertion + anchor), encoding="utf-8")


REQUEST_DTO = """package {{ package_name }}.dto;

import java.math.BigDecimal;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;

public class ComposeExamPaperRequest {

    private String paperName;
    private Long subjectId;
    private Long creatorId;
    private BigDecimal expectedTotalScore;
    private BigDecimal passScore;
    private Integer paperType;
    private Integer status;
    private String description;
    private Map<Integer, Integer> typeQuotas;
    private List<QuestionItem> questions = new ArrayList<>();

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

    public BigDecimal getExpectedTotalScore() {
        return expectedTotalScore;
    }

    public void setExpectedTotalScore(BigDecimal expectedTotalScore) {
        this.expectedTotalScore = expectedTotalScore;
    }

    public BigDecimal getPassScore() {
        return passScore;
    }

    public void setPassScore(BigDecimal passScore) {
        this.passScore = passScore;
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

    public Map<Integer, Integer> getTypeQuotas() {
        return typeQuotas;
    }

    public void setTypeQuotas(Map<Integer, Integer> typeQuotas) {
        this.typeQuotas = typeQuotas;
    }

    public List<QuestionItem> getQuestions() {
        return questions;
    }

    public void setQuestions(List<QuestionItem> questions) {
        this.questions = questions;
    }

    public static class QuestionItem {
        private Long questionId;
        private BigDecimal questionScore;
        private Integer sortOrder;

        public Long getQuestionId() {
            return questionId;
        }

        public void setQuestionId(Long questionId) {
            this.questionId = questionId;
        }

        public BigDecimal getQuestionScore() {
            return questionScore;
        }

        public void setQuestionScore(BigDecimal questionScore) {
            this.questionScore = questionScore;
        }

        public Integer getSortOrder() {
            return sortOrder;
        }

        public void setSortOrder(Integer sortOrder) {
            this.sortOrder = sortOrder;
        }
    }
}
"""


RESULT_DTO = """package {{ package_name }}.dto;

import java.math.BigDecimal;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

public class ComposeExamPaperResult {

    private boolean valid;
    private Long paperId;
    private Long subjectId;
    private BigDecimal actualTotalScore = BigDecimal.ZERO;
    private int questionCount;
    private Map<Integer, Integer> typeCounts = new LinkedHashMap<>();
    private List<String> errors = new ArrayList<>();
    private List<String> warnings = new ArrayList<>();

    public boolean isValid() {
        return valid;
    }

    public void setValid(boolean valid) {
        this.valid = valid;
    }

    public Long getPaperId() {
        return paperId;
    }

    public void setPaperId(Long paperId) {
        this.paperId = paperId;
    }

    public Long getSubjectId() {
        return subjectId;
    }

    public void setSubjectId(Long subjectId) {
        this.subjectId = subjectId;
    }

    public BigDecimal getActualTotalScore() {
        return actualTotalScore;
    }

    public void setActualTotalScore(BigDecimal actualTotalScore) {
        this.actualTotalScore = actualTotalScore;
    }

    public int getQuestionCount() {
        return questionCount;
    }

    public void setQuestionCount(int questionCount) {
        this.questionCount = questionCount;
    }

    public Map<Integer, Integer> getTypeCounts() {
        return typeCounts;
    }

    public void setTypeCounts(Map<Integer, Integer> typeCounts) {
        this.typeCounts = typeCounts;
    }

    public List<String> getErrors() {
        return errors;
    }

    public void setErrors(List<String> errors) {
        this.errors = errors;
    }

    public List<String> getWarnings() {
        return warnings;
    }

    public void setWarnings(List<String> warnings) {
        this.warnings = warnings;
    }
}
"""


SERVICE = """package {{ package_name }}.service;

import com.baomidou.mybatisplus.extension.service.IService;
import {{ package_name }}.dto.ComposeExamPaperRequest;
import {{ package_name }}.dto.ComposeExamPaperResult;
import {{ package_name }}.entity.ExamPaper;

public interface ExamPaperService extends IService<ExamPaper> {
    ComposeExamPaperResult compose(ComposeExamPaperRequest request);
}
"""


SERVICE_IMPL = """package {{ package_name }}.service.impl;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.extension.service.impl.ServiceImpl;
import {{ package_name }}.dto.ComposeExamPaperRequest;
import {{ package_name }}.dto.ComposeExamPaperResult;
import {{ package_name }}.entity.ExamPaper;
import {{ package_name }}.entity.ExamPaperQuestion;
import {{ package_name }}.entity.Question;
import {{ package_name }}.mapper.ExamPaperMapper;
import {{ package_name }}.service.ExamPaperQuestionService;
import {{ package_name }}.service.ExamPaperService;
import {{ package_name }}.service.QuestionService;
import java.math.BigDecimal;
import java.time.LocalDateTime;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Service
public class ExamPaperServiceImpl extends ServiceImpl<ExamPaperMapper, ExamPaper> implements ExamPaperService {

    private final QuestionService questionService;
    private final ExamPaperQuestionService examPaperQuestionService;

    public ExamPaperServiceImpl(
            QuestionService questionService,
            ExamPaperQuestionService examPaperQuestionService
    ) {
        this.questionService = questionService;
        this.examPaperQuestionService = examPaperQuestionService;
    }

    @Override
    @Transactional
    public ComposeExamPaperResult compose(ComposeExamPaperRequest request) {
        ComposeExamPaperResult result = validateComposition(request);
        if (!result.isValid()) {
            return result;
        }

        LocalDateTime now = LocalDateTime.now();
        ExamPaper paper = new ExamPaper();
        paper.setPaperName(request.getPaperName());
        paper.setSubjectId(request.getSubjectId());
        paper.setCreatorId(request.getCreatorId());
        paper.setTotalScore(result.getActualTotalScore());
        paper.setPassScore(request.getPassScore());
        paper.setQuestionCount(result.getQuestionCount());
        paper.setPaperType(request.getPaperType() == null ? 1 : request.getPaperType());
        paper.setStatus(request.getStatus() == null ? 1 : request.getStatus());
        paper.setDescription(request.getDescription());
        paper.setCreateTime(now);
        paper.setUpdateTime(now);
        paper.setIsDeleted(0);
        save(paper);

        List<ExamPaperQuestion> relations = new ArrayList<>();
        int index = 1;
        for (ComposeExamPaperRequest.QuestionItem item : request.getQuestions()) {
            ExamPaperQuestion relation = new ExamPaperQuestion();
            relation.setPaperId(paper.getId());
            relation.setQuestionId(item.getQuestionId());
            relation.setQuestionScore(item.getQuestionScore());
            relation.setSortOrder(item.getSortOrder() == null ? index : item.getSortOrder());
            relation.setCreateTime(now);
            relation.setUpdateTime(now);
            relation.setIsDeleted(0);
            relations.add(relation);
            index++;
        }
        examPaperQuestionService.saveBatch(relations);
        result.setPaperId(paper.getId());
        result.getWarnings().add("Paper has been created.");
        return result;
    }

    private ComposeExamPaperResult validateComposition(ComposeExamPaperRequest request) {
        ComposeExamPaperResult result = new ComposeExamPaperResult();
        result.setValid(false);

        if (request == null) {
            result.getErrors().add("Request body is required.");
            return result;
        }
        result.setSubjectId(request.getSubjectId());
        if (isBlank(request.getPaperName())) {
            result.getErrors().add("Paper name is required.");
        }
        if (request.getSubjectId() == null) {
            result.getErrors().add("Subject is required.");
        }
        if (request.getExpectedTotalScore() == null || request.getExpectedTotalScore().compareTo(BigDecimal.ZERO) <= 0) {
            result.getErrors().add("Expected total score must be greater than zero.");
        }
        if (request.getQuestions() == null || request.getQuestions().isEmpty()) {
            result.getErrors().add("At least one question is required.");
            return result;
        }

        Set<Long> seenQuestionIds = new HashSet<>();
        Set<Long> duplicateQuestionIds = new HashSet<>();
        List<Long> requestedIds = new ArrayList<>();
        BigDecimal actualTotalScore = BigDecimal.ZERO;
        int line = 1;
        for (ComposeExamPaperRequest.QuestionItem item : request.getQuestions()) {
            if (item == null || item.getQuestionId() == null) {
                result.getErrors().add("Question row " + line + " requires questionId.");
            } else {
                requestedIds.add(item.getQuestionId());
                if (!seenQuestionIds.add(item.getQuestionId())) {
                    duplicateQuestionIds.add(item.getQuestionId());
                }
            }
            if (item == null || item.getQuestionScore() == null || item.getQuestionScore().compareTo(BigDecimal.ZERO) <= 0) {
                result.getErrors().add("Question row " + line + " requires a positive score.");
            } else {
                actualTotalScore = actualTotalScore.add(item.getQuestionScore());
            }
            line++;
        }
        result.setActualTotalScore(actualTotalScore);
        result.setQuestionCount(request.getQuestions().size());
        if (!duplicateQuestionIds.isEmpty()) {
            result.getErrors().add("Duplicate question ids: " + duplicateQuestionIds);
        }

        Map<Long, Question> questionMap = new LinkedHashMap<>();
        if (!requestedIds.isEmpty()) {
            List<Question> questions = questionService.list(
                    new LambdaQueryWrapper<Question>()
                            .in(Question::getId, requestedIds)
                            .eq(Question::getIsDeleted, 0)
            );
            for (Question question : questions) {
                questionMap.put(question.getId(), question);
            }
        }

        Map<Integer, Integer> typeCounts = new LinkedHashMap<>();
        for (Long questionId : requestedIds) {
            Question question = questionMap.get(questionId);
            if (question == null) {
                result.getErrors().add("Question does not exist or has been deleted: " + questionId);
                continue;
            }
            if (!Integer.valueOf(1).equals(question.getStatus())) {
                result.getErrors().add("Question is not enabled: " + questionId);
            }
            if (request.getSubjectId() != null && !request.getSubjectId().equals(question.getSubjectId())) {
                result.getErrors().add("Question subject mismatch: " + questionId);
            }
            Integer type = question.getQuestionType();
            typeCounts.put(type, typeCounts.getOrDefault(type, 0) + 1);
        }
        result.setTypeCounts(typeCounts);

        if (request.getExpectedTotalScore() != null && actualTotalScore.compareTo(request.getExpectedTotalScore()) != 0) {
            result.getErrors().add("Actual total score " + actualTotalScore + " does not match expected score " + request.getExpectedTotalScore() + ".");
        }
        if (request.getTypeQuotas() != null && !request.getTypeQuotas().isEmpty()) {
            for (Map.Entry<Integer, Integer> entry : request.getTypeQuotas().entrySet()) {
                Integer expected = entry.getValue() == null ? 0 : entry.getValue();
                Integer actual = typeCounts.getOrDefault(entry.getKey(), 0);
                if (!actual.equals(expected)) {
                    result.getErrors().add("Question type " + entry.getKey() + " count is " + actual + ", expected " + expected + ".");
                }
            }
        }
        if (request.getPassScore() != null && request.getExpectedTotalScore() != null
                && request.getPassScore().compareTo(request.getExpectedTotalScore()) > 0) {
            result.getErrors().add("Pass score cannot be greater than expected total score.");
        }

        result.setValid(result.getErrors().isEmpty());
        return result;
    }

    private boolean isBlank(String value) {
        return value == null || value.trim().isEmpty();
    }
}
"""


CONTROLLER = """package {{ package_name }}.controller;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import {{ package_name }}.common.PageResult;
import {{ package_name }}.common.Result;
import {{ package_name }}.dto.ComposeExamPaperRequest;
import {{ package_name }}.dto.ComposeExamPaperResult;
import {{ package_name }}.entity.ExamPaper;
import {{ package_name }}.service.ExamPaperService;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/exam-paper")
public class ExamPaperController {

    private final ExamPaperService examPaperService;

    public ExamPaperController(ExamPaperService examPaperService) {
        this.examPaperService = examPaperService;
    }

    @GetMapping
    public Result<PageResult<ExamPaper>> page(
            @RequestParam(defaultValue = "1") long current,
            @RequestParam(defaultValue = "10") long size
    ) {
        Page<ExamPaper> page = examPaperService.page(new Page<>(current, size));
        return Result.success(PageResult.of(page));
    }

    @GetMapping("/{id}")
    public Result<ExamPaper> getById(@PathVariable Long id) {
        return Result.success(examPaperService.getById(id));
    }

    @PostMapping
    public Result<ExamPaper> create(@RequestBody ExamPaper request) {
        examPaperService.save(request);
        return Result.success(request);
    }

    @PostMapping("/compose")
    public Result<ComposeExamPaperResult> compose(@RequestBody ComposeExamPaperRequest request) {
        ComposeExamPaperResult result = examPaperService.compose(request);
        if (!result.isValid()) {
            return Result.fail(String.join("; ", result.getErrors()), result);
        }
        return Result.success(result);
    }

    @PutMapping("/{id}")
    public Result<ExamPaper> update(@PathVariable Long id, @RequestBody ExamPaper request) {
        request.setId(id);
        examPaperService.updateById(request);
        return Result.success(request);
    }

    @DeleteMapping("/{id}")
    public Result<Void> remove(@PathVariable Long id) {
        examPaperService.removeById(id);
        return Result.success();
    }
}
"""


EXAM_PAPER_API = """import { request } from '@/api/request'

const baseUrl = '/exam-paper'

export const examPaperApi = {
  page(params?: Record<string, unknown>) {
    return request.get(baseUrl, { params })
  },
  detail(id: number | string) {
    return request.get(`${baseUrl}/${id}`)
  },
  create(data: Record<string, unknown>) {
    return request.post(baseUrl, data)
  },
  update(id: number | string, data: Record<string, unknown>) {
    return request.put(`${baseUrl}/${id}`, data)
  },
  remove(id: number | string) {
    return request.delete(`${baseUrl}/${id}`)
  },
  compose(data: Record<string, unknown>) {
    return request.post(`${baseUrl}/compose`, data)
  },
}
"""


PAPER_COMPOSE_VIEW = """<template>
  <section class="compose-page">
    <div class="page-heading">
      <div>
        <p>[[ feature_slug ]]</p>
        <h2>Paper Composition Workspace</h2>
      </div>
      <el-tag :type="selectedQuestions.length ? 'success' : 'info'" effect="plain">
        {{ selectedQuestions.length }} questions / {{ actualTotalScore }} points
      </el-tag>
    </div>

    <div class="compose-grid">
      <section class="compose-panel">
        <h3>Composition Rules</h3>
        <el-form label-width="128px" class="compose-form">
          <el-form-item label="Paper name">
            <el-input v-model="paperForm.paperName" placeholder="Enter paper name" />
          </el-form-item>
          <el-form-item label="Subject">
            <el-select v-model="paperForm.subjectId" filterable placeholder="Select subject" class="form-control">
              <el-option v-for="item in subjectOptions" :key="item.id" :label="item.label" :value="item.id" />
            </el-select>
          </el-form-item>
          <el-form-item label="Creator">
            <el-select v-model="paperForm.creatorId" filterable clearable placeholder="Select teacher" class="form-control">
              <el-option v-for="item in teacherOptions" :key="item.id" :label="item.label" :value="item.id" />
            </el-select>
          </el-form-item>
          <el-form-item label="Expected score">
            <el-input-number v-model="paperForm.expectedTotalScore" :min="1" class="form-control" />
          </el-form-item>
          <el-form-item label="Pass score">
            <el-input-number v-model="paperForm.passScore" :min="0" class="form-control" />
          </el-form-item>
        </el-form>

        <div class="quota-block">
          <h4>Question Type Quotas</h4>
          <div class="quota-grid">
            <label v-for="item in questionTypes" :key="item.value">
              <span>{{ item.label }}</span>
              <el-input-number v-model="typeQuotas[item.value]" :min="0" controls-position="right" />
            </label>
          </div>
        </div>

        <div class="compose-actions">
          <el-button @click="loadBaseData">Refresh</el-button>
          <el-button type="primary" :loading="submitting" @click="submitCompose">Validate and Create</el-button>
        </div>
      </section>

      <section class="compose-panel">
        <h3>Question Bank</h3>
        <div class="question-list">
          <article
            v-for="question in filteredQuestions"
            :key="question.id"
            :class="['question-card', { selected: selectedQuestionIds.has(question.id) }]"
          >
            <div>
              <strong>{{ question.title }}</strong>
              <span>{{ typeLabel(question.questionType) }} / {{ subjectLabel(question.subjectId) }} / {{ question.score }} pts</span>
            </div>
            <el-button
              :type="selectedQuestionIds.has(question.id) ? 'danger' : 'primary'"
              plain
              @click="toggleQuestion(question)"
            >
              {{ selectedQuestionIds.has(question.id) ? 'Remove' : 'Add' }}
            </el-button>
          </article>
        </div>
      </section>
    </div>

    <section class="compose-panel selected-panel">
      <div class="page-heading compact">
        <div>
          <p>selected questions</p>
          <h3>Paper Question List</h3>
        </div>
        <el-button text type="danger" @click="selectedQuestions = []">Clear</el-button>
      </div>
      <el-table :data="selectedQuestions" border stripe empty-text="Add questions from the question bank">
        <el-table-column prop="id" label="ID" width="90" />
        <el-table-column prop="title" label="Title" min-width="260" show-overflow-tooltip />
        <el-table-column label="Type" width="120">
          <template #default="{ row }">{{ typeLabel(row.questionType) }}</template>
        </el-table-column>
        <el-table-column label="Subject" width="160">
          <template #default="{ row }">{{ subjectLabel(row.subjectId) }}</template>
        </el-table-column>
        <el-table-column label="Score" width="170">
          <template #default="{ row }">
            <el-input-number v-model="row.questionScore" :min="1" controls-position="right" />
          </template>
        </el-table-column>
      </el-table>
    </section>

    <section v-if="composeResult" class="compose-panel result-panel">
      <div class="page-heading compact">
        <div>
          <p>validation result</p>
          <h3>Rule Check Result</h3>
        </div>
        <el-tag :type="composeResult.valid ? 'success' : 'danger'" effect="dark">
          {{ composeResult.valid ? 'Passed' : 'Rejected' }}
        </el-tag>
      </div>
      <div class="result-metrics">
        <span>Paper ID: {{ composeResult.paperId ?? '-' }}</span>
        <span>Questions: {{ composeResult.questionCount ?? 0 }}</span>
        <span>Total: {{ composeResult.actualTotalScore ?? 0 }}</span>
      </div>
      <el-alert
        v-for="error in composeResult.errors ?? []"
        :key="error"
        :title="error"
        type="error"
        show-icon
        :closable="false"
      />
      <el-alert
        v-for="warning in composeResult.warnings ?? []"
        :key="warning"
        :title="warning"
        type="success"
        show-icon
        :closable="false"
      />
    </section>
  </section>
</template>

<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { examPaperApi } from '@/api/modules/exam_paper'
import { questionApi } from '@/api/modules/question'
import { subjectApi } from '@/api/modules/subject'
import { sysUserApi } from '@/api/modules/sys_user'

type Row = Record<string, any>

const questionTypes = [
  { value: 1, label: 'Single choice' },
  { value: 2, label: 'Multiple choice' },
  { value: 3, label: 'True/False' },
  { value: 4, label: 'Blank filling' },
  { value: 5, label: 'Short answer' },
]

const paperForm = reactive({
  paperName: 'Generated validation paper',
  subjectId: 1,
  creatorId: 2,
  expectedTotalScore: 10,
  passScore: 6,
})
const typeQuotas = reactive<Record<number, number>>({
  1: 2,
  2: 0,
  3: 0,
  4: 0,
  5: 0,
})
const questions = ref<Row[]>([])
const selectedQuestions = ref<Row[]>([])
const subjectOptions = ref<Array<{ id: number; label: string }>>([])
const teacherOptions = ref<Array<{ id: number; label: string }>>([])
const composeResult = ref<Row | null>(null)
const submitting = ref(false)

const selectedQuestionIds = computed(() => new Set(selectedQuestions.value.map(item => item.id)))
const filteredQuestions = computed(() => questions.value.filter(item => item.status === 1))
const actualTotalScore = computed(() =>
  selectedQuestions.value.reduce((total, item) => total + Number(item.questionScore ?? 0), 0),
)

function pagePayload(response: any) {
  return response?.data ?? response ?? {}
}

function typeLabel(value: number | string | undefined) {
  return questionTypes.find(item => `${item.value}` === `${value}`)?.label ?? `Type ${value ?? '-'}`
}

function subjectLabel(value: number | string | undefined) {
  if (value === undefined || value === null) {
    return '-'
  }
  return subjectOptions.value.find(item => `${item.id}` === `${value}`)?.label ?? `Subject #${value}`
}

async function loadBaseData() {
  const [subjectResponse, userResponse, questionResponse] = await Promise.all([
    subjectApi.page({ current: 1, size: 100 }) as any,
    sysUserApi.page({ current: 1, size: 100 }) as any,
    questionApi.page({ current: 1, size: 200 }) as any,
  ])
  subjectOptions.value = (pagePayload(subjectResponse).records ?? []).map((item: Row) => ({
    id: Number(item.id),
    label: item.subjectName ? `${item.subjectName}` : `Subject #${item.id}`,
  }))
  teacherOptions.value = (pagePayload(userResponse).records ?? []).map((item: Row) => ({
    id: Number(item.id),
    label: item.realName ? `${item.realName}` : `User #${item.id}`,
  }))
  questions.value = (pagePayload(questionResponse).records ?? []).map((item: Row) => ({
    ...item,
    questionScore: Number(item.score ?? 0),
  }))
}

function toggleQuestion(question: Row) {
  if (selectedQuestionIds.value.has(question.id)) {
    selectedQuestions.value = selectedQuestions.value.filter(item => item.id !== question.id)
    return
  }
  selectedQuestions.value = [
    ...selectedQuestions.value,
    {
      ...question,
      questionScore: Number(question.score ?? 0),
    },
  ]
}

async function submitCompose() {
  submitting.value = true
  composeResult.value = null
  try {
    const response = await examPaperApi.compose({
      paperName: paperForm.paperName,
      subjectId: paperForm.subjectId,
      creatorId: paperForm.creatorId,
      expectedTotalScore: paperForm.expectedTotalScore,
      passScore: paperForm.passScore,
      paperType: 1,
      status: 1,
      description: 'Created by the paper composition workspace.',
      typeQuotas,
      questions: selectedQuestions.value.map((item, index) => ({
        questionId: item.id,
        questionScore: item.questionScore,
        sortOrder: index + 1,
      })),
    }) as any
    if (response.code === 0) {
      composeResult.value = response.data
      ElMessage.success('Paper created')
    } else {
      composeResult.value = response.data ?? {
        valid: false,
        errors: [response.message || 'Composition rejected'],
        actualTotalScore: actualTotalScore.value,
        questionCount: selectedQuestions.value.length,
      }
      ElMessage.error(response.message || 'Composition rejected')
    }
  } finally {
    submitting.value = false
  }
}

onMounted(async () => {
  await loadBaseData()
  selectedQuestions.value = questions.value
    .filter(item => item.subjectId === paperForm.subjectId && item.questionType === 1)
    .slice(0, 2)
    .map(item => ({ ...item, questionScore: Number(item.score ?? 0) }))
})
</script>
"""


PUBLISH_REQUEST_DTO = """package {{ package_name }}.dto;

import java.time.LocalDateTime;
import java.util.ArrayList;
import java.util.List;

public class PublishExamRequest {

    private String examName;
    private Long paperId;
    private Long creatorId;
    private LocalDateTime startTime;
    private LocalDateTime endTime;
    private Integer durationMinutes;
    private Integer allowSubmitTimes;
    private String remark;
    private List<Long> classIds = new ArrayList<>();
    private List<Long> studentIds = new ArrayList<>();

    public String getExamName() {
        return examName;
    }

    public void setExamName(String examName) {
        this.examName = examName;
    }

    public Long getPaperId() {
        return paperId;
    }

    public void setPaperId(Long paperId) {
        this.paperId = paperId;
    }

    public Long getCreatorId() {
        return creatorId;
    }

    public void setCreatorId(Long creatorId) {
        this.creatorId = creatorId;
    }

    public LocalDateTime getStartTime() {
        return startTime;
    }

    public void setStartTime(LocalDateTime startTime) {
        this.startTime = startTime;
    }

    public LocalDateTime getEndTime() {
        return endTime;
    }

    public void setEndTime(LocalDateTime endTime) {
        this.endTime = endTime;
    }

    public Integer getDurationMinutes() {
        return durationMinutes;
    }

    public void setDurationMinutes(Integer durationMinutes) {
        this.durationMinutes = durationMinutes;
    }

    public Integer getAllowSubmitTimes() {
        return allowSubmitTimes;
    }

    public void setAllowSubmitTimes(Integer allowSubmitTimes) {
        this.allowSubmitTimes = allowSubmitTimes;
    }

    public String getRemark() {
        return remark;
    }

    public void setRemark(String remark) {
        this.remark = remark;
    }

    public List<Long> getClassIds() {
        return classIds;
    }

    public void setClassIds(List<Long> classIds) {
        this.classIds = classIds;
    }

    public List<Long> getStudentIds() {
        return studentIds;
    }

    public void setStudentIds(List<Long> studentIds) {
        this.studentIds = studentIds;
    }
}
"""


PUBLISH_RESULT_DTO = """package {{ package_name }}.dto;

import java.util.ArrayList;
import java.util.List;

public class PublishExamResult {

    private boolean valid;
    private Long examId;
    private Long paperId;
    private Long subjectId;
    private int assignedStudentCount;
    private List<Long> assignedStudentIds = new ArrayList<>();
    private List<String> errors = new ArrayList<>();
    private List<String> warnings = new ArrayList<>();

    public boolean isValid() {
        return valid;
    }

    public void setValid(boolean valid) {
        this.valid = valid;
    }

    public Long getExamId() {
        return examId;
    }

    public void setExamId(Long examId) {
        this.examId = examId;
    }

    public Long getPaperId() {
        return paperId;
    }

    public void setPaperId(Long paperId) {
        this.paperId = paperId;
    }

    public Long getSubjectId() {
        return subjectId;
    }

    public void setSubjectId(Long subjectId) {
        this.subjectId = subjectId;
    }

    public int getAssignedStudentCount() {
        return assignedStudentCount;
    }

    public void setAssignedStudentCount(int assignedStudentCount) {
        this.assignedStudentCount = assignedStudentCount;
    }

    public List<Long> getAssignedStudentIds() {
        return assignedStudentIds;
    }

    public void setAssignedStudentIds(List<Long> assignedStudentIds) {
        this.assignedStudentIds = assignedStudentIds;
    }

    public List<String> getErrors() {
        return errors;
    }

    public void setErrors(List<String> errors) {
        this.errors = errors;
    }

    public List<String> getWarnings() {
        return warnings;
    }

    public void setWarnings(List<String> warnings) {
        this.warnings = warnings;
    }
}
"""


EXAM_SERVICE = """package {{ package_name }}.service;

import com.baomidou.mybatisplus.extension.service.IService;
import {{ package_name }}.dto.PublishExamRequest;
import {{ package_name }}.dto.PublishExamResult;
import {{ package_name }}.entity.Exam;

public interface ExamService extends IService<Exam> {
    PublishExamResult publish(PublishExamRequest request);
}
"""


EXAM_SERVICE_IMPL = """package {{ package_name }}.service.impl;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.extension.service.impl.ServiceImpl;
import {{ package_name }}.dto.PublishExamRequest;
import {{ package_name }}.dto.PublishExamResult;
import {{ package_name }}.entity.Exam;
import {{ package_name }}.entity.ExamPaper;
import {{ package_name }}.entity.ExamStudent;
import {{ package_name }}.entity.SysUser;
import {{ package_name }}.mapper.ExamMapper;
import {{ package_name }}.service.ExamPaperService;
import {{ package_name }}.service.ExamService;
import {{ package_name }}.service.ExamStudentService;
import {{ package_name }}.service.SysUserService;
import java.time.LocalDateTime;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Service
public class ExamServiceImpl extends ServiceImpl<ExamMapper, Exam> implements ExamService {

    private final ExamPaperService examPaperService;
    private final ExamStudentService examStudentService;
    private final SysUserService sysUserService;

    public ExamServiceImpl(
            ExamPaperService examPaperService,
            ExamStudentService examStudentService,
            SysUserService sysUserService
    ) {
        this.examPaperService = examPaperService;
        this.examStudentService = examStudentService;
        this.sysUserService = sysUserService;
    }

    @Override
    @Transactional
    public PublishExamResult publish(PublishExamRequest request) {
        PublishExamResult result = validatePublishRequest(request);
        if (!result.isValid()) {
            return result;
        }

        ExamPaper paper = examPaperService.getById(request.getPaperId());
        LocalDateTime now = LocalDateTime.now();
        Exam exam = new Exam();
        exam.setExamName(request.getExamName());
        exam.setPaperId(request.getPaperId());
        exam.setSubjectId(paper.getSubjectId());
        exam.setCreatorId(request.getCreatorId());
        exam.setStartTime(request.getStartTime());
        exam.setEndTime(request.getEndTime());
        exam.setDurationMinutes(request.getDurationMinutes());
        exam.setAllowSubmitTimes(request.getAllowSubmitTimes() == null ? 1 : request.getAllowSubmitTimes());
        exam.setStatus(1);
        exam.setRemark(request.getRemark());
        exam.setCreateTime(now);
        exam.setUpdateTime(now);
        exam.setIsDeleted(0);
        save(exam);

        List<ExamStudent> assignments = new ArrayList<>();
        Map<Long, SysUser> targetStudents = resolveTargetStudents(request);
        Set<Long> classAssignIds = new HashSet<>(safeList(request.getClassIds()));
        for (SysUser student : targetStudents.values()) {
            ExamStudent assignment = new ExamStudent();
            assignment.setExamId(exam.getId());
            assignment.setStudentId(student.getId());
            assignment.setClassId(student.getClassId());
            assignment.setAssignType(classAssignIds.contains(student.getClassId()) ? 1 : 2);
            assignment.setStatus(0);
            assignment.setCreateTime(now);
            assignment.setUpdateTime(now);
            assignment.setIsDeleted(0);
            assignments.add(assignment);
        }
        examStudentService.saveBatch(assignments);

        result.setExamId(exam.getId());
        result.setPaperId(paper.getId());
        result.setSubjectId(paper.getSubjectId());
        result.setAssignedStudentCount(assignments.size());
        result.getWarnings().add("Exam has been published for " + assignments.size() + " students.");
        return result;
    }

    private PublishExamResult validatePublishRequest(PublishExamRequest request) {
        PublishExamResult result = new PublishExamResult();
        result.setValid(false);
        if (request == null) {
            result.getErrors().add("Request body is required.");
            return result;
        }

        result.setPaperId(request.getPaperId());
        if (isBlank(request.getExamName())) {
            result.getErrors().add("Exam name is required.");
        }
        if (request.getPaperId() == null) {
            result.getErrors().add("Paper is required.");
        } else {
            ExamPaper paper = examPaperService.getById(request.getPaperId());
            if (paper == null || Integer.valueOf(1).equals(paper.getIsDeleted())) {
                result.getErrors().add("Paper does not exist or has been deleted.");
            } else if (!Integer.valueOf(1).equals(paper.getStatus())) {
                result.getErrors().add("Paper is not enabled.");
            } else {
                result.setSubjectId(paper.getSubjectId());
            }
        }
        if (request.getCreatorId() == null) {
            result.getErrors().add("Creator is required.");
        }
        if (request.getStartTime() == null || request.getEndTime() == null) {
            result.getErrors().add("Start time and end time are required.");
        } else if (!request.getStartTime().isBefore(request.getEndTime())) {
            result.getErrors().add("Start time must be before end time.");
        }
        if (request.getDurationMinutes() == null || request.getDurationMinutes() <= 0) {
            result.getErrors().add("Duration must be greater than zero.");
        }
        if (isEmpty(request.getClassIds()) && isEmpty(request.getStudentIds())) {
            result.getErrors().add("At least one class or student target is required.");
        }

        List<Long> duplicateStudents = findDuplicates(safeList(request.getStudentIds()));
        if (!duplicateStudents.isEmpty()) {
            result.getErrors().add("Duplicate student ids: " + duplicateStudents);
        }

        Map<Long, SysUser> targetStudents = resolveTargetStudents(request);
        if (targetStudents.isEmpty()) {
            result.getErrors().add("No enabled students can be assigned.");
        }
        result.setAssignedStudentIds(new ArrayList<>(targetStudents.keySet()));
        result.setAssignedStudentCount(targetStudents.size());
        result.setValid(result.getErrors().isEmpty());
        return result;
    }

    private Map<Long, SysUser> resolveTargetStudents(PublishExamRequest request) {
        Map<Long, SysUser> students = new LinkedHashMap<>();
        if (request == null) {
            return students;
        }
        List<Long> classIds = safeList(request.getClassIds());
        if (!classIds.isEmpty()) {
            List<SysUser> classStudents = sysUserService.list(
                    new LambdaQueryWrapper<SysUser>()
                            .in(SysUser::getClassId, classIds)
                            .eq(SysUser::getRoleType, 3)
                            .eq(SysUser::getStatus, 1)
                            .eq(SysUser::getIsDeleted, 0)
            );
            for (SysUser student : classStudents) {
                students.put(student.getId(), student);
            }
        }
        List<Long> studentIds = safeList(request.getStudentIds());
        if (!studentIds.isEmpty()) {
            List<SysUser> directStudents = sysUserService.list(
                    new LambdaQueryWrapper<SysUser>()
                            .in(SysUser::getId, studentIds)
                            .eq(SysUser::getRoleType, 3)
                            .eq(SysUser::getStatus, 1)
                            .eq(SysUser::getIsDeleted, 0)
            );
            for (SysUser student : directStudents) {
                students.put(student.getId(), student);
            }
        }
        return students;
    }

    private List<Long> safeList(List<Long> values) {
        return values == null ? List.of() : values;
    }

    private boolean isEmpty(List<Long> values) {
        return values == null || values.isEmpty();
    }

    private List<Long> findDuplicates(List<Long> values) {
        Set<Long> seen = new HashSet<>();
        Set<Long> duplicates = new HashSet<>();
        for (Long value : values) {
            if (value != null && !seen.add(value)) {
                duplicates.add(value);
            }
        }
        return new ArrayList<>(duplicates);
    }

    private boolean isBlank(String value) {
        return value == null || value.trim().isEmpty();
    }
}
"""


EXAM_CONTROLLER = """package {{ package_name }}.controller;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import {{ package_name }}.common.PageResult;
import {{ package_name }}.common.Result;
import {{ package_name }}.dto.PublishExamRequest;
import {{ package_name }}.dto.PublishExamResult;
import {{ package_name }}.entity.Exam;
import {{ package_name }}.service.ExamService;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/exam")
public class ExamController {

    private final ExamService examService;

    public ExamController(ExamService examService) {
        this.examService = examService;
    }

    @GetMapping
    public Result<PageResult<Exam>> page(
            @RequestParam(defaultValue = "1") long current,
            @RequestParam(defaultValue = "10") long size
    ) {
        Page<Exam> page = examService.page(new Page<>(current, size));
        return Result.success(PageResult.of(page));
    }

    @GetMapping("/{id}")
    public Result<Exam> getById(@PathVariable Long id) {
        return Result.success(examService.getById(id));
    }

    @PostMapping
    public Result<Exam> create(@RequestBody Exam request) {
        examService.save(request);
        return Result.success(request);
    }

    @PostMapping("/publish")
    public Result<PublishExamResult> publish(@RequestBody PublishExamRequest request) {
        PublishExamResult result = examService.publish(request);
        if (!result.isValid()) {
            return Result.fail(String.join("; ", result.getErrors()), result);
        }
        return Result.success(result);
    }

    @PutMapping("/{id}")
    public Result<Exam> update(@PathVariable Long id, @RequestBody Exam request) {
        request.setId(id);
        examService.updateById(request);
        return Result.success(request);
    }

    @DeleteMapping("/{id}")
    public Result<Void> remove(@PathVariable Long id) {
        examService.removeById(id);
        return Result.success();
    }
}
"""


EXAM_API = """import { request } from '@/api/request'

const baseUrl = '/exam'

export const examApi = {
  page(params?: Record<string, unknown>) {
    return request.get(baseUrl, { params })
  },
  detail(id: number | string) {
    return request.get(`${baseUrl}/${id}`)
  },
  create(data: Record<string, unknown>) {
    return request.post(baseUrl, data)
  },
  update(id: number | string, data: Record<string, unknown>) {
    return request.put(`${baseUrl}/${id}`, data)
  },
  remove(id: number | string) {
    return request.delete(`${baseUrl}/${id}`)
  },
  publish(data: Record<string, unknown>) {
    return request.post(`${baseUrl}/publish`, data)
  },
}
"""


EXAM_PUBLISH_VIEW = """<template>
  <section class="publish-page">
    <div class="page-heading">
      <div>
        <p>[[ feature_slug ]]</p>
        <h2>Exam Publishing Wizard</h2>
      </div>
      <el-tag :type="targetStudentCount ? 'success' : 'info'" effect="plain">
        {{ targetStudentCount }} target students
      </el-tag>
    </div>

    <div class="publish-steps">
      <article><span>01</span><strong>Paper</strong><small>Only enabled papers can be published.</small></article>
      <article><span>02</span><strong>Time window</strong><small>Start time must be before end time.</small></article>
      <article><span>03</span><strong>Targets</strong><small>Assign by class and optional individual students.</small></article>
    </div>

    <div class="publish-grid">
      <section class="compose-panel">
        <h3>Exam Information</h3>
        <el-form label-width="128px" class="compose-form">
          <el-form-item label="Exam name">
            <el-input v-model="publishForm.examName" placeholder="Enter exam name" />
          </el-form-item>
          <el-form-item label="Paper">
            <el-select v-model="publishForm.paperId" filterable placeholder="Select paper" class="form-control">
              <el-option v-for="item in enabledPaperOptions" :key="item.id" :label="item.label" :value="item.id" />
            </el-select>
          </el-form-item>
          <el-form-item label="Creator">
            <el-select v-model="publishForm.creatorId" filterable placeholder="Select creator" class="form-control">
              <el-option v-for="item in teacherOptions" :key="item.id" :label="item.label" :value="item.id" />
            </el-select>
          </el-form-item>
          <el-form-item label="Time window">
            <el-date-picker
              v-model="timeRange"
              type="datetimerange"
              range-separator="to"
              start-placeholder="Start"
              end-placeholder="End"
              value-format="YYYY-MM-DDTHH:mm:ss"
              class="form-control"
            />
          </el-form-item>
          <el-form-item label="Duration">
            <el-input-number v-model="publishForm.durationMinutes" :min="1" class="form-control" />
          </el-form-item>
          <el-form-item label="Submit times">
            <el-input-number v-model="publishForm.allowSubmitTimes" :min="1" class="form-control" />
          </el-form-item>
          <el-form-item label="Remark">
            <el-input v-model="publishForm.remark" type="textarea" :rows="3" placeholder="Optional exam notes" />
          </el-form-item>
        </el-form>
      </section>

      <section class="compose-panel">
        <h3>Target Scope</h3>
        <div class="target-block">
          <h4>Assign by class</h4>
          <el-checkbox-group v-model="selectedClassIds">
            <el-checkbox v-for="item in classOptions" :key="item.id" :label="item.id">
              {{ item.label }}
            </el-checkbox>
          </el-checkbox-group>
        </div>
        <div class="target-block">
          <h4>Add individual students</h4>
          <el-select v-model="selectedStudentIds" multiple filterable placeholder="Select students" class="form-control">
            <el-option v-for="item in studentOptions" :key="item.id" :label="item.label" :value="item.id" />
          </el-select>
        </div>
        <div class="publish-actions">
          <el-button @click="loadBaseData">Refresh</el-button>
          <el-button type="primary" :loading="submitting" @click="submitPublish">Publish Exam</el-button>
        </div>
      </section>
    </div>

    <section v-if="publishResult" class="compose-panel result-panel">
      <div class="page-heading compact">
        <div>
          <p>publish result</p>
          <h3>Publish Result</h3>
        </div>
        <el-tag :type="publishResult.valid ? 'success' : 'danger'" effect="dark">
          {{ publishResult.valid ? 'Published' : 'Rejected' }}
        </el-tag>
      </div>
      <div class="result-metrics">
        <span>Exam ID: {{ publishResult.examId ?? '-' }}</span>
        <span>Paper ID: {{ publishResult.paperId ?? '-' }}</span>
        <span>Subject ID: {{ publishResult.subjectId ?? '-' }}</span>
        <span>Students: {{ publishResult.assignedStudentCount ?? 0 }}</span>
      </div>
      <el-alert v-for="error in publishResult.errors ?? []" :key="error" :title="error" type="error" show-icon :closable="false" />
      <el-alert v-for="warning in publishResult.warnings ?? []" :key="warning" :title="warning" type="success" show-icon :closable="false" />
    </section>
  </section>
</template>

<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { examApi } from '@/api/modules/exam'
import { examPaperApi } from '@/api/modules/exam_paper'
import { studentClassApi } from '@/api/modules/student_class'
import { sysUserApi } from '@/api/modules/sys_user'

type Row = Record<string, any>

const publishForm = reactive({
  examName: 'Generated publishing lifecycle exam',
  paperId: 1,
  creatorId: 2,
  durationMinutes: 90,
  allowSubmitTimes: 1,
  remark: 'Created by the exam publishing wizard.',
})
const timeRange = ref<[string, string]>(['2026-06-20T09:00:00', '2026-06-20T10:30:00'])
const selectedClassIds = ref<number[]>([1])
const selectedStudentIds = ref<number[]>([])
const paperOptions = ref<Array<{ id: number; label: string; status: number }>>([])
const classOptions = ref<Array<{ id: number; label: string }>>([])
const teacherOptions = ref<Array<{ id: number; label: string }>>([])
const studentOptions = ref<Array<{ id: number; label: string; classId?: number }>>([])
const publishResult = ref<Row | null>(null)
const submitting = ref(false)

const enabledPaperOptions = computed(() => paperOptions.value.filter(item => item.status === 1))
const targetStudentCount = computed(() => {
  const target = new Set<number>()
  for (const classId of selectedClassIds.value) {
    studentOptions.value.filter(item => item.classId === classId).forEach(item => target.add(item.id))
  }
  selectedStudentIds.value.forEach(id => target.add(id))
  return target.size
})

function pagePayload(response: any) {
  return response?.data ?? response ?? {}
}

async function loadBaseData() {
  const [paperResponse, classResponse, userResponse] = await Promise.all([
    examPaperApi.page({ current: 1, size: 100 }) as any,
    studentClassApi.page({ current: 1, size: 100 }) as any,
    sysUserApi.page({ current: 1, size: 100 }) as any,
  ])
  paperOptions.value = (pagePayload(paperResponse).records ?? []).map((item: Row) => ({
    id: Number(item.id),
    status: Number(item.status ?? 0),
    label: item.paperName ? `${item.paperName} / ${item.totalScore ?? 0} pts` : `Paper #${item.id}`,
  }))
  classOptions.value = (pagePayload(classResponse).records ?? []).map((item: Row) => ({
    id: Number(item.id),
    label: item.className ? `${item.className}` : `Class #${item.id}`,
  }))
  const users = pagePayload(userResponse).records ?? []
  teacherOptions.value = users
    .filter((item: Row) => item.roleType === 1 || item.roleType === 2)
    .map((item: Row) => ({
      id: Number(item.id),
      label: item.realName ? `${item.realName}` : `User #${item.id}`,
    }))
  studentOptions.value = users
    .filter((item: Row) => item.roleType === 3 && item.status === 1)
    .map((item: Row) => ({
      id: Number(item.id),
      classId: item.classId === undefined || item.classId === null ? undefined : Number(item.classId),
      label: item.realName ? `${item.realName} / Class #${item.classId ?? '-'}` : `Student #${item.id}`,
    }))
}

async function submitPublish() {
  submitting.value = true
  publishResult.value = null
  try {
    const response = await examApi.publish({
      examName: publishForm.examName,
      paperId: publishForm.paperId,
      creatorId: publishForm.creatorId,
      startTime: timeRange.value?.[0],
      endTime: timeRange.value?.[1],
      durationMinutes: publishForm.durationMinutes,
      allowSubmitTimes: publishForm.allowSubmitTimes,
      remark: publishForm.remark,
      classIds: selectedClassIds.value,
      studentIds: selectedStudentIds.value,
    }) as any
    if (response.code === 0) {
      publishResult.value = response.data
      ElMessage.success('Exam published')
    } else {
      publishResult.value = response.data ?? {
        valid: false,
        errors: [response.message || 'Exam publish rejected'],
        assignedStudentCount: targetStudentCount.value,
      }
      ElMessage.error(response.message || 'Exam publish rejected')
    }
  } finally {
    submitting.value = false
  }
}

onMounted(loadBaseData)
</script>
"""


SCORE_RESULT_DTO = """package {{ package_name }}.dto;

import java.math.BigDecimal;
import java.util.ArrayList;
import java.util.List;

public class ExamScoreStatResult {

    private int examCount;
    private int assignedStudentCount;
    private int submittedStudentCount;
    private BigDecimal averageScore = BigDecimal.ZERO;
    private BigDecimal highestScore = BigDecimal.ZERO;
    private BigDecimal passRate = BigDecimal.ZERO;
    private List<ExamScoreItem> exams = new ArrayList<>();
    private List<ClassScoreItem> classes = new ArrayList<>();

    public int getExamCount() { return examCount; }
    public void setExamCount(int examCount) { this.examCount = examCount; }
    public int getAssignedStudentCount() { return assignedStudentCount; }
    public void setAssignedStudentCount(int assignedStudentCount) { this.assignedStudentCount = assignedStudentCount; }
    public int getSubmittedStudentCount() { return submittedStudentCount; }
    public void setSubmittedStudentCount(int submittedStudentCount) { this.submittedStudentCount = submittedStudentCount; }
    public BigDecimal getAverageScore() { return averageScore; }
    public void setAverageScore(BigDecimal averageScore) { this.averageScore = averageScore; }
    public BigDecimal getHighestScore() { return highestScore; }
    public void setHighestScore(BigDecimal highestScore) { this.highestScore = highestScore; }
    public BigDecimal getPassRate() { return passRate; }
    public void setPassRate(BigDecimal passRate) { this.passRate = passRate; }
    public List<ExamScoreItem> getExams() { return exams; }
    public void setExams(List<ExamScoreItem> exams) { this.exams = exams; }
    public List<ClassScoreItem> getClasses() { return classes; }
    public void setClasses(List<ClassScoreItem> classes) { this.classes = classes; }

    public static class ExamScoreItem {
        private Long examId;
        private String examName;
        private Long subjectId;
        private int assignedCount;
        private int submittedCount;
        private BigDecimal averageScore = BigDecimal.ZERO;
        private BigDecimal highestScore = BigDecimal.ZERO;
        private BigDecimal passRate = BigDecimal.ZERO;

        public Long getExamId() { return examId; }
        public void setExamId(Long examId) { this.examId = examId; }
        public String getExamName() { return examName; }
        public void setExamName(String examName) { this.examName = examName; }
        public Long getSubjectId() { return subjectId; }
        public void setSubjectId(Long subjectId) { this.subjectId = subjectId; }
        public int getAssignedCount() { return assignedCount; }
        public void setAssignedCount(int assignedCount) { this.assignedCount = assignedCount; }
        public int getSubmittedCount() { return submittedCount; }
        public void setSubmittedCount(int submittedCount) { this.submittedCount = submittedCount; }
        public BigDecimal getAverageScore() { return averageScore; }
        public void setAverageScore(BigDecimal averageScore) { this.averageScore = averageScore; }
        public BigDecimal getHighestScore() { return highestScore; }
        public void setHighestScore(BigDecimal highestScore) { this.highestScore = highestScore; }
        public BigDecimal getPassRate() { return passRate; }
        public void setPassRate(BigDecimal passRate) { this.passRate = passRate; }
    }

    public static class ClassScoreItem {
        private Long classId;
        private int assignedCount;
        private int submittedCount;
        private BigDecimal averageScore = BigDecimal.ZERO;
        private BigDecimal highestScore = BigDecimal.ZERO;
        private BigDecimal passRate = BigDecimal.ZERO;

        public Long getClassId() { return classId; }
        public void setClassId(Long classId) { this.classId = classId; }
        public int getAssignedCount() { return assignedCount; }
        public void setAssignedCount(int assignedCount) { this.assignedCount = assignedCount; }
        public int getSubmittedCount() { return submittedCount; }
        public void setSubmittedCount(int submittedCount) { this.submittedCount = submittedCount; }
        public BigDecimal getAverageScore() { return averageScore; }
        public void setAverageScore(BigDecimal averageScore) { this.averageScore = averageScore; }
        public BigDecimal getHighestScore() { return highestScore; }
        public void setHighestScore(BigDecimal highestScore) { this.highestScore = highestScore; }
        public BigDecimal getPassRate() { return passRate; }
        public void setPassRate(BigDecimal passRate) { this.passRate = passRate; }
    }
}
"""


SCORE_SERVICE = """package {{ package_name }}.service;

import {{ package_name }}.dto.ExamScoreStatResult;

public interface ScoreStatService {
    ExamScoreStatResult examScore(Long examId);
}
"""


SCORE_SERVICE_IMPL = """package {{ package_name }}.service.impl;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import {{ package_name }}.dto.ExamScoreStatResult;
import {{ package_name }}.entity.Exam;
import {{ package_name }}.entity.ExamRecord;
import {{ package_name }}.entity.ExamStudent;
import {{ package_name }}.service.ExamRecordService;
import {{ package_name }}.service.ExamService;
import {{ package_name }}.service.ExamStudentService;
import {{ package_name }}.service.ScoreStatService;
import java.math.BigDecimal;
import java.math.RoundingMode;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import org.springframework.stereotype.Service;

@Service
public class ScoreStatServiceImpl implements ScoreStatService {

    private final ExamService examService;
    private final ExamStudentService examStudentService;
    private final ExamRecordService examRecordService;

    public ScoreStatServiceImpl(
            ExamService examService,
            ExamStudentService examStudentService,
            ExamRecordService examRecordService
    ) {
        this.examService = examService;
        this.examStudentService = examStudentService;
        this.examRecordService = examRecordService;
    }

    @Override
    public ExamScoreStatResult examScore(Long examId) {
        List<Exam> exams = loadExams(examId);
        List<Long> examIds = exams.stream().map(Exam::getId).toList();
        if (examIds.isEmpty()) {
            return new ExamScoreStatResult();
        }

        List<ExamStudent> assignments = examStudentService.list(
                new LambdaQueryWrapper<ExamStudent>()
                        .in(ExamStudent::getExamId, examIds)
                        .eq(ExamStudent::getIsDeleted, 0)
        );
        List<ExamRecord> records = examRecordService.list(
                new LambdaQueryWrapper<ExamRecord>()
                        .in(ExamRecord::getExamId, examIds)
                        .eq(ExamRecord::getIsDeleted, 0)
                        .ne(ExamRecord::getRecordStatus, 3)
        );

        ExamScoreStatResult result = new ExamScoreStatResult();
        result.setExamCount(exams.size());
        result.setAssignedStudentCount(assignments.size());
        result.setSubmittedStudentCount(records.size());
        result.setAverageScore(average(records));
        result.setHighestScore(highest(records));
        result.setPassRate(passRate(records));
        result.setExams(buildExamItems(exams, assignments, records));
        result.setClasses(buildClassItems(assignments, records));
        return result;
    }

    private List<Exam> loadExams(Long examId) {
        LambdaQueryWrapper<Exam> wrapper = new LambdaQueryWrapper<Exam>()
                .eq(Exam::getIsDeleted, 0)
                .orderByDesc(Exam::getCreateTime);
        if (examId != null) {
            wrapper.eq(Exam::getId, examId);
        }
        return examService.list(wrapper);
    }

    private List<ExamScoreStatResult.ExamScoreItem> buildExamItems(
            List<Exam> exams,
            List<ExamStudent> assignments,
            List<ExamRecord> records
    ) {
        List<ExamScoreStatResult.ExamScoreItem> items = new ArrayList<>();
        for (Exam exam : exams) {
            List<ExamStudent> examAssignments = assignments.stream()
                    .filter(item -> exam.getId().equals(item.getExamId()))
                    .toList();
            List<ExamRecord> examRecords = records.stream()
                    .filter(item -> exam.getId().equals(item.getExamId()))
                    .toList();
            ExamScoreStatResult.ExamScoreItem item = new ExamScoreStatResult.ExamScoreItem();
            item.setExamId(exam.getId());
            item.setExamName(exam.getExamName());
            item.setSubjectId(exam.getSubjectId());
            item.setAssignedCount(examAssignments.size());
            item.setSubmittedCount(examRecords.size());
            item.setAverageScore(average(examRecords));
            item.setHighestScore(highest(examRecords));
            item.setPassRate(passRate(examRecords));
            items.add(item);
        }
        return items;
    }

    private List<ExamScoreStatResult.ClassScoreItem> buildClassItems(
            List<ExamStudent> assignments,
            List<ExamRecord> records
    ) {
        Map<Long, List<ExamStudent>> assignmentsByClass = new LinkedHashMap<>();
        for (ExamStudent assignment : assignments) {
            Long classId = assignment.getClassId() == null ? 0L : assignment.getClassId();
            assignmentsByClass.computeIfAbsent(classId, key -> new ArrayList<>()).add(assignment);
        }

        Map<String, ExamRecord> recordByExamAndStudent = new HashMap<>();
        for (ExamRecord record : records) {
            recordByExamAndStudent.put(record.getExamId() + ":" + record.getStudentId(), record);
        }

        List<ExamScoreStatResult.ClassScoreItem> items = new ArrayList<>();
        for (Map.Entry<Long, List<ExamStudent>> entry : assignmentsByClass.entrySet()) {
            List<ExamRecord> classRecords = new ArrayList<>();
            for (ExamStudent assignment : entry.getValue()) {
                ExamRecord record = recordByExamAndStudent.get(assignment.getExamId() + ":" + assignment.getStudentId());
                if (record != null) {
                    classRecords.add(record);
                }
            }
            ExamScoreStatResult.ClassScoreItem item = new ExamScoreStatResult.ClassScoreItem();
            item.setClassId(entry.getKey());
            item.setAssignedCount(entry.getValue().size());
            item.setSubmittedCount(classRecords.size());
            item.setAverageScore(average(classRecords));
            item.setHighestScore(highest(classRecords));
            item.setPassRate(passRate(classRecords));
            items.add(item);
        }
        return items;
    }

    private BigDecimal average(List<ExamRecord> records) {
        if (records.isEmpty()) {
            return BigDecimal.ZERO;
        }
        BigDecimal total = BigDecimal.ZERO;
        for (ExamRecord record : records) {
            total = total.add(score(record));
        }
        return total.divide(BigDecimal.valueOf(records.size()), 2, RoundingMode.HALF_UP);
    }

    private BigDecimal highest(List<ExamRecord> records) {
        BigDecimal highest = BigDecimal.ZERO;
        for (ExamRecord record : records) {
            BigDecimal score = score(record);
            if (score.compareTo(highest) > 0) {
                highest = score;
            }
        }
        return highest;
    }

    private BigDecimal passRate(List<ExamRecord> records) {
        if (records.isEmpty()) {
            return BigDecimal.ZERO;
        }
        long passed = records.stream().filter(record -> Integer.valueOf(1).equals(record.getIsPassed())).count();
        return BigDecimal.valueOf(passed)
                .multiply(BigDecimal.valueOf(100))
                .divide(BigDecimal.valueOf(records.size()), 2, RoundingMode.HALF_UP);
    }

    private BigDecimal score(ExamRecord record) {
        return record.getTotalScore() == null ? BigDecimal.ZERO : record.getTotalScore();
    }
}
"""


STAT_CONTROLLER = """package {{ package_name }}.controller;

import {{ package_name }}.common.Result;
import {{ package_name }}.dto.ExamScoreStatResult;
import {{ package_name }}.service.ScoreStatService;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/stat")
public class StatController {

    private final ScoreStatService scoreStatService;

    public StatController(ScoreStatService scoreStatService) {
        this.scoreStatService = scoreStatService;
    }

    @GetMapping("/exam-score")
    public Result<ExamScoreStatResult> examScore(@RequestParam(required = false) Long examId) {
        return Result.success(scoreStatService.examScore(examId));
    }
}
"""


STAT_API = """import { request } from '@/api/request'

const baseUrl = '/stat'

export const statApi = {
  examScore(params?: Record<string, unknown>) {
    return request.get(`${baseUrl}/exam-score`, { params })
  },
}
"""


SCORE_STAT_VIEW = """<template>
  <section class="score-page">
    <div class="page-heading">
      <div>
        <p>[[ feature_slug ]]</p>
        <h2>Score Analysis Page</h2>
      </div>
      <div class="score-filter">
        <el-select v-model="selectedExamId" clearable filterable placeholder="All exams" class="stat-select">
          <el-option v-for="item in examOptions" :key="item.id" :label="item.label" :value="item.id" />
        </el-select>
        <el-button type="primary" :loading="loading" @click="loadStats">Refresh</el-button>
      </div>
    </div>

    <div class="stat-metrics">
      <article><span>Exams</span><strong>{{ stats.examCount ?? 0 }}</strong></article>
      <article><span>Assigned</span><strong>{{ stats.assignedStudentCount ?? 0 }}</strong></article>
      <article><span>Submitted</span><strong>{{ stats.submittedStudentCount ?? 0 }}</strong></article>
      <article><span>Average</span><strong>{{ stats.averageScore ?? 0 }}</strong></article>
      <article><span>Highest</span><strong>{{ stats.highestScore ?? 0 }}</strong></article>
      <article><span>Pass rate</span><strong>{{ stats.passRate ?? 0 }}%</strong></article>
    </div>

    <section class="compose-panel">
      <div class="page-heading compact">
        <div>
          <p>exam dimension</p>
          <h3>Exam Dimension</h3>
        </div>
      </div>
      <el-table v-loading="loading" :data="stats.exams ?? []" border stripe empty-text="No score statistics">
        <el-table-column prop="examId" label="Exam ID" width="90" />
        <el-table-column prop="examName" label="Exam name" min-width="220" show-overflow-tooltip />
        <el-table-column prop="subjectId" label="Subject" width="100" />
        <el-table-column prop="assignedCount" label="Assigned" width="100" />
        <el-table-column prop="submittedCount" label="Submitted" width="110" />
        <el-table-column prop="averageScore" label="Average" width="110" />
        <el-table-column prop="highestScore" label="Highest" width="110" />
        <el-table-column label="Pass rate" width="140">
          <template #default="{ row }">
            <el-progress :percentage="Number(row.passRate ?? 0)" :stroke-width="10" />
          </template>
        </el-table-column>
      </el-table>
    </section>

    <section class="compose-panel">
      <div class="page-heading compact">
        <div>
          <p>class dimension</p>
          <h3>Class Dimension</h3>
        </div>
      </div>
      <el-table v-loading="loading" :data="stats.classes ?? []" border stripe empty-text="No class statistics">
        <el-table-column label="Class" min-width="180">
          <template #default="{ row }">{{ classLabel(row.classId) }}</template>
        </el-table-column>
        <el-table-column prop="assignedCount" label="Assigned" width="100" />
        <el-table-column prop="submittedCount" label="Submitted" width="110" />
        <el-table-column prop="averageScore" label="Average" width="110" />
        <el-table-column prop="highestScore" label="Highest" width="110" />
        <el-table-column label="Pass rate" width="140">
          <template #default="{ row }">
            <el-progress :percentage="Number(row.passRate ?? 0)" :stroke-width="10" />
          </template>
        </el-table-column>
      </el-table>
    </section>
  </section>
</template>

<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { examApi } from '@/api/modules/exam'
import { statApi } from '@/api/modules/stat'
import { studentClassApi } from '@/api/modules/student_class'

type Row = Record<string, any>

const loading = ref(false)
const selectedExamId = ref<number | undefined>()
const stats = ref<Row>({})
const examOptions = ref<Array<{ id: number; label: string }>>([])
const classOptions = ref<Array<{ id: number; label: string }>>([])

function pagePayload(response: any) {
  return response?.data ?? response ?? {}
}

function classLabel(value: number | string | undefined) {
  if (value === undefined || value === null || Number(value) === 0) {
    return 'Unassigned class'
  }
  return classOptions.value.find(item => `${item.id}` === `${value}`)?.label ?? `Class #${value}`
}

async function loadOptions() {
  const [examResponse, classResponse] = await Promise.all([
    examApi.page({ current: 1, size: 100 }) as any,
    studentClassApi.page({ current: 1, size: 100 }) as any,
  ])
  examOptions.value = (pagePayload(examResponse).records ?? []).map((item: Row) => ({
    id: Number(item.id),
    label: item.examName ? `${item.examName}` : `Exam #${item.id}`,
  }))
  classOptions.value = (pagePayload(classResponse).records ?? []).map((item: Row) => ({
    id: Number(item.id),
    label: item.className ? `${item.className}` : `Class #${item.id}`,
  }))
}

async function loadStats() {
  loading.value = true
  try {
    const response = await statApi.examScore({
      examId: selectedExamId.value || undefined,
    }) as any
    stats.value = response.data ?? response ?? {}
  } finally {
    loading.value = false
  }
}

onMounted(async () => {
  await loadOptions()
  await loadStats()
})
</script>
"""


GENERIC_REQUEST_DTO = """package {{ package_name }}.dto;

import java.util.LinkedHashMap;
import java.util.Map;

public class {{ class_prefix }}Request {

    private Long pathId;
    private String action;
    private Map<String, Object> payload = new LinkedHashMap<>();
    private Map<String, String> params = new LinkedHashMap<>();

    public Long getPathId() {
        return pathId;
    }

    public void setPathId(Long pathId) {
        this.pathId = pathId;
    }

    public String getAction() {
        return action;
    }

    public void setAction(String action) {
        this.action = action;
    }

    public Map<String, Object> getPayload() {
        return payload;
    }

    public void setPayload(Map<String, Object> payload) {
        this.payload = payload;
    }

    public Map<String, String> getParams() {
        return params;
    }

    public void setParams(Map<String, String> params) {
        this.params = params;
    }
}
"""


GENERIC_RESULT_DTO = """package {{ package_name }}.dto;

import java.time.LocalDateTime;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

public class {{ class_prefix }}Result {

    private boolean accepted;
    private String projectSlug = "{{ project_slug }}";
    private String featureSlug = "{{ feature_slug }}";
    private String apiFocus = "{{ api_focus }}";
    private String acceptanceCheck = "{{ acceptance_check }}";
    private LocalDateTime handledAt = LocalDateTime.now();
    private Map<String, Object> data = new LinkedHashMap<>();
    private List<String> errors = new ArrayList<>();
    private List<String> warnings = new ArrayList<>();

    public boolean isAccepted() {
        return accepted;
    }

    public void setAccepted(boolean accepted) {
        this.accepted = accepted;
    }

    public String getProjectSlug() {
        return projectSlug;
    }

    public void setProjectSlug(String projectSlug) {
        this.projectSlug = projectSlug;
    }

    public String getFeatureSlug() {
        return featureSlug;
    }

    public void setFeatureSlug(String featureSlug) {
        this.featureSlug = featureSlug;
    }

    public String getApiFocus() {
        return apiFocus;
    }

    public void setApiFocus(String apiFocus) {
        this.apiFocus = apiFocus;
    }

    public String getAcceptanceCheck() {
        return acceptanceCheck;
    }

    public void setAcceptanceCheck(String acceptanceCheck) {
        this.acceptanceCheck = acceptanceCheck;
    }

    public LocalDateTime getHandledAt() {
        return handledAt;
    }

    public void setHandledAt(LocalDateTime handledAt) {
        this.handledAt = handledAt;
    }

    public Map<String, Object> getData() {
        return data;
    }

    public void setData(Map<String, Object> data) {
        this.data = data;
    }

    public List<String> getErrors() {
        return errors;
    }

    public void setErrors(List<String> errors) {
        this.errors = errors;
    }

    public List<String> getWarnings() {
        return warnings;
    }

    public void setWarnings(List<String> warnings) {
        this.warnings = warnings;
    }
}
"""


GENERIC_SERVICE = """package {{ package_name }}.service;

import {{ package_name }}.dto.{{ class_prefix }}Request;
import {{ package_name }}.dto.{{ class_prefix }}Result;

public interface {{ class_prefix }}Service {
    {{ class_prefix }}Result execute({{ class_prefix }}Request request);
}
"""


GENERIC_SERVICE_IMPL = """package {{ package_name }}.service.impl;

import {{ package_name }}.dto.{{ class_prefix }}Request;
import {{ package_name }}.dto.{{ class_prefix }}Result;
import {{ package_name }}.service.{{ class_prefix }}Service;
import java.time.LocalDateTime;
import org.springframework.stereotype.Service;

@Service
public class {{ class_prefix }}ServiceImpl implements {{ class_prefix }}Service {

    @Override
    public {{ class_prefix }}Result execute({{ class_prefix }}Request request) {
        {{ class_prefix }}Result result = new {{ class_prefix }}Result();
        if (request == null) {
            result.getErrors().add("Request body is required.");
            result.setAccepted(false);
            return result;
        }
        result.setAccepted(true);
        result.setHandledAt(LocalDateTime.now());
        result.getData().put("action", request.getAction());
        result.getData().put("pathId", request.getPathId());
        result.getData().put("payload", request.getPayload());
        result.getData().put("params", request.getParams());
        result.getWarnings().add("Generated v0 business handler executed. Replace with domain-specific persistence rules when smoke data is finalized.");
        return result;
    }
}
"""


GENERIC_CONTROLLER = """package {{ package_name }}.controller;

import {{ package_name }}.common.Result;
import {{ package_name }}.dto.{{ class_prefix }}Request;
import {{ package_name }}.dto.{{ class_prefix }}Result;
import {{ package_name }}.service.{{ class_prefix }}Service;
import java.util.LinkedHashMap;
import java.util.Map;
{% if has_request_body %}import org.springframework.web.bind.annotation.RequestBody;
{% endif %}{% if method == "GET" %}import org.springframework.web.bind.annotation.RequestParam;
{% endif %}{% if has_path_variables %}import org.springframework.web.bind.annotation.PathVariable;
{% endif %}import org.springframework.web.bind.annotation.{{ method.title() }}Mapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api")
public class {{ class_prefix }}Controller {

    private final {{ class_prefix }}Service service;

    public {{ class_prefix }}Controller({{ class_prefix }}Service service) {
        this.service = service;
    }

    @{{ method.title() }}Mapping("{{ spring_path }}")
    public Result<{{ class_prefix }}Result> execute(
{% if has_path_variables %}            @PathVariable Long {{ path_variables[0] }}{% if has_request_body or method == "GET" %},
{% endif %}{% endif %}{% if has_request_body %}            @RequestBody(required = false) Map<String, Object> payload
{% elif method == "GET" %}            @RequestParam Map<String, String> params
{% endif %}    ) {
        {{ class_prefix }}Request request = new {{ class_prefix }}Request();
        request.setAction("{{ feature_slug }}");
{% if has_path_variables %}        request.setPathId({{ path_variables[0] }});
{% endif %}{% if has_request_body %}        request.setPayload(payload == null ? new LinkedHashMap<>() : payload);
{% elif method == "GET" %}        request.setParams(params);
{% endif %}        {{ class_prefix }}Result result = service.execute(request);
        if (!result.isAccepted()) {
            return Result.fail(String.join("; ", result.getErrors()));
        }
        return Result.success(result);
    }
}
"""


GENERIC_API = """import { request } from '@/api/request'

const apiPath = '{{ frontend_path }}'

function resolvePath(data?: Record<string, unknown>) {
  return apiPath.replace(/\\{([a-zA-Z_][a-zA-Z0-9_]*)\\}/g, (_match, key) => `${data?.[key] ?? data?.id ?? ''}`)
}

export const {{ api_name }}Api = {
  execute(data: Record<string, unknown> = {}) {
{% if method == "GET" %}    return request.get(resolvePath(data), { params: data })
{% elif method == "PUT" %}    return request.put(resolvePath(data), data)
{% elif method == "DELETE" %}    return request.delete(resolvePath(data), { data })
{% else %}    return request.post(resolvePath(data), data)
{% endif %}  },
}
"""


GENERIC_VIEW = """<template>
  <section class="crud-page">
    <div class="page-heading">
      <div>
        <p>[[ project_slug ]] / [[ feature_slug ]]</p>
        <h2>[[ frontend_page ]]</h2>
      </div>
      <el-tag type="primary" effect="plain">[[ method ]] [[ frontend_path ]]</el-tag>
    </div>

    <div class="toolbar">
      <el-input v-model="form.id" clearable placeholder="Path id, when the API contains {id}" />
      <el-input v-model="form.keyword" clearable placeholder="Keyword or business note" />
      <el-button type="primary" :loading="loading" @click="executeFeature">Execute</el-button>
    </div>

    <section class="compose-panel">
      <h3>Acceptance Target</h3>
      <p class="feature-copy">[[ acceptance_check ]]</p>
      <el-alert
        v-if="result"
        :title="result.accepted ? 'Business handler accepted the request' : 'Business handler rejected the request'"
        :type="result.accepted ? 'success' : 'error'"
        show-icon
        :closable="false"
      />
      <pre v-if="result" class="feature-result">{{ JSON.stringify(result, null, 2) }}</pre>
    </section>
  </section>
</template>

<script setup lang="ts">
import { reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { [[ api_name ]]Api } from '@/api/modules/[[ module_name ]]'

type FeatureResult = Record<string, any>

const loading = ref(false)
const result = ref<FeatureResult | null>(null)
const form = reactive({
  id: '',
  keyword: '',
})

async function executeFeature() {
  loading.value = true
  result.value = null
  try {
    const response = await [[ api_name ]]Api.execute({
      id: form.id || undefined,
      keyword: form.keyword || undefined,
      source: 'generated-feature-page',
    }) as any
    result.value = response.data ?? response
    if (response.code === 0) {
      ElMessage.success('Feature request succeeded')
    } else {
      ElMessage.error(response.message || 'Feature request rejected')
    }
  } finally {
    loading.value = false
  }
}
</script>
"""


COMPOSE_CSS = """

/* business-feature-codegen: paper-composition-validation */
.compose-page {
  display: grid;
  gap: 16px;
}

.compose-grid {
  display: grid;
  grid-template-columns: minmax(360px, 0.9fr) minmax(420px, 1.1fr);
  gap: 16px;
}

.compose-panel {
  background: #ffffff;
  border: 1px solid #e5e7eb;
  border-radius: 8px;
  padding: 18px;
}

.compose-panel h3,
.compose-panel h4 {
  margin: 0 0 14px;
}

.compose-form {
  max-width: 560px;
}

.quota-block {
  border-top: 1px solid #e5e7eb;
  margin-top: 12px;
  padding-top: 14px;
}

.quota-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 12px;
}

.quota-grid label {
  display: grid;
  gap: 6px;
  color: #475569;
  font-size: 13px;
}

.compose-actions {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
  margin-top: 18px;
}

.question-list {
  display: grid;
  gap: 10px;
  max-height: 540px;
  overflow: auto;
}

.question-card {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  border: 1px solid #e2e8f0;
  border-radius: 8px;
  padding: 12px;
  background: #f8fafc;
}

.question-card.selected {
  border-color: #2b6f8f;
  background: #eef9fc;
}

.question-card strong,
.question-card span {
  display: block;
}

.question-card span {
  color: #64748b;
  font-size: 12px;
  margin-top: 4px;
}

.page-heading.compact {
  margin-bottom: 14px;
}

.result-metrics {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  margin-bottom: 12px;
}

.result-metrics span {
  background: #f1f5f9;
  border-radius: 6px;
  color: #334155;
  padding: 8px 10px;
}

.result-panel .el-alert + .el-alert {
  margin-top: 8px;
}

.publish-page,
.score-page {
  display: grid;
  gap: 16px;
}

.publish-steps,
.stat-metrics {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 12px;
}

.publish-steps article,
.stat-metrics article {
  border: 1px solid #e2e8f0;
  border-radius: 8px;
  background: #ffffff;
  padding: 14px;
}

.publish-steps span,
.stat-metrics span {
  color: #64748b;
  font-size: 12px;
}

.publish-steps strong,
.stat-metrics strong {
  display: block;
  color: #0f172a;
  font-size: 20px;
  margin-top: 6px;
}

.publish-steps small {
  display: block;
  color: #64748b;
  margin-top: 4px;
}

.publish-grid {
  display: grid;
  grid-template-columns: minmax(360px, 1fr) minmax(360px, 1fr);
  gap: 16px;
}

.target-block {
  border: 1px solid #e2e8f0;
  border-radius: 8px;
  padding: 14px;
  margin-bottom: 14px;
}

.publish-actions,
.score-filter {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
}

.stat-select {
  width: 280px;
}

@media (max-width: 1100px) {
  .compose-grid {
    grid-template-columns: 1fr;
  }

  .publish-grid,
  .publish-steps,
  .stat-metrics {
    grid-template-columns: 1fr;
  }
}
"""


def inject_frontend_routes(frontend_dir: Path) -> None:
    inject_route(frontend_dir, "PaperComposeView", "PaperComposeView.vue", "/paper-compose", "paperCompose")


def inject_route(
    frontend_dir: Path,
    component_name: str,
    view_file: str,
    route_path: str,
    route_name: str,
) -> None:
    router_path = frontend_dir / "src/router/index.ts"
    text = router_path.read_text(encoding="utf-8-sig")
    repaired = re.sub(r"(\.vue')(?=import\s)", r"\1\n", text)
    if repaired != text:
        router_path.write_text(repaired, encoding="utf-8")
    ensure_contains(
        router_path,
        component_name,
        f"\nimport {component_name} from '@/views/{view_file}'",
        "\n\nconst router = createRouter",
    )
    route_block = f"""    {{
      path: '{route_path}',
      name: '{route_name}',
      component: {component_name},
    }},
"""
    ensure_contains(router_path, f"name: '{route_name}'", route_block, "  ],")


def inject_frontend_menu(frontend_dir: Path) -> None:
    inject_menu(frontend_dir, "/paper-compose", "Paper Compose", "compose", "        <RouterLink to=\"/exam-paper-question\">")


def inject_menu(frontend_dir: Path, route_path: str, label: str, small: str, anchor: str) -> None:
    app_path = frontend_dir / "src/App.vue"
    menu_block = f"""        <RouterLink to="{route_path}">
          <span>{label}</span>
          <small>{small}</small>
        </RouterLink>
"""
    ensure_contains(app_path, f'to="{route_path}"', menu_block, anchor)


def inject_frontend_styles(frontend_dir: Path) -> None:
    css_path = frontend_dir / "src/styles/base.css"
    text = css_path.read_text(encoding="utf-8-sig")
    if "business-feature-codegen: paper-composition-validation" in text:
        return
    css_path.write_text(text.rstrip() + COMPOSE_CSS, encoding="utf-8")


def generate_paper_composition_validation(project_dir: Path, plan: FeaturePlan) -> list[Path]:
    backend_dir = project_dir / "backend"
    frontend_dir = project_dir / "frontend"
    java_root = backend_dir / "src/main/java" / Path(*ROOT_PACKAGE.split("."))
    context = {
        "package_name": ROOT_PACKAGE,
        "feature_slug": plan.feature_slug,
        "api_focus": plan.api_focus,
        "frontend_page": plan.frontend_page,
        "acceptance_check": plan.acceptance_check,
    }
    generated = [
        java_root / "dto/ComposeExamPaperRequest.java",
        java_root / "dto/ComposeExamPaperResult.java",
        java_root / "service/ExamPaperService.java",
        java_root / "service/impl/ExamPaperServiceImpl.java",
        java_root / "controller/ExamPaperController.java",
        frontend_dir / "src/api/modules/exam_paper.ts",
        frontend_dir / "src/views/PaperComposeView.vue",
    ]

    write(generated[0], render(REQUEST_DTO, context))
    write(generated[1], render(RESULT_DTO, context))
    write(generated[2], render(SERVICE, context))
    write(generated[3], render(SERVICE_IMPL, context))
    write(generated[4], render(CONTROLLER, context))
    write(generated[5], render(EXAM_PAPER_API, context))
    write(generated[6], render_vue(PAPER_COMPOSE_VIEW, context))

    inject_frontend_routes(frontend_dir)
    inject_frontend_menu(frontend_dir)
    inject_frontend_styles(frontend_dir)
    return generated


def generate_exam_lifecycle_states(project_dir: Path, plan: FeaturePlan) -> list[Path]:
    backend_dir = project_dir / "backend"
    frontend_dir = project_dir / "frontend"
    java_root = backend_dir / "src/main/java" / Path(*ROOT_PACKAGE.split("."))
    context = {
        "package_name": ROOT_PACKAGE,
        "feature_slug": plan.feature_slug,
        "api_focus": plan.api_focus,
        "frontend_page": plan.frontend_page,
        "acceptance_check": plan.acceptance_check,
    }
    generated = [
        java_root / "dto/PublishExamRequest.java",
        java_root / "dto/PublishExamResult.java",
        java_root / "service/ExamService.java",
        java_root / "service/impl/ExamServiceImpl.java",
        java_root / "controller/ExamController.java",
        frontend_dir / "src/api/modules/exam.ts",
        frontend_dir / "src/views/ExamPublishView.vue",
    ]

    write(generated[0], render(PUBLISH_REQUEST_DTO, context))
    write(generated[1], render(PUBLISH_RESULT_DTO, context))
    write(generated[2], render(EXAM_SERVICE, context))
    write(generated[3], render(EXAM_SERVICE_IMPL, context))
    write(generated[4], render(EXAM_CONTROLLER, context))
    write(generated[5], render(EXAM_API, context))
    write(generated[6], render_vue(EXAM_PUBLISH_VIEW, context))

    inject_route(frontend_dir, "ExamPublishView", "ExamPublishView.vue", "/exam-publish", "examPublish")
    inject_menu(frontend_dir, "/exam-publish", "Exam Publish", "publish", "        <RouterLink to=\"/exam-student\">")
    inject_frontend_styles(frontend_dir)
    return generated


def generate_score_dashboard(project_dir: Path, plan: FeaturePlan) -> list[Path]:
    backend_dir = project_dir / "backend"
    frontend_dir = project_dir / "frontend"
    java_root = backend_dir / "src/main/java" / Path(*ROOT_PACKAGE.split("."))
    context = {
        "package_name": ROOT_PACKAGE,
        "feature_slug": plan.feature_slug,
        "api_focus": plan.api_focus,
        "frontend_page": plan.frontend_page,
        "acceptance_check": plan.acceptance_check,
    }
    generated = [
        java_root / "dto/ExamScoreStatResult.java",
        java_root / "service/ScoreStatService.java",
        java_root / "service/impl/ScoreStatServiceImpl.java",
        java_root / "controller/StatController.java",
        frontend_dir / "src/api/modules/stat.ts",
        frontend_dir / "src/views/ScoreStatView.vue",
    ]

    write(generated[0], render(SCORE_RESULT_DTO, context))
    write(generated[1], render(SCORE_SERVICE, context))
    write(generated[2], render(SCORE_SERVICE_IMPL, context))
    write(generated[3], render(STAT_CONTROLLER, context))
    write(generated[4], render(STAT_API, context))
    write(generated[5], render_vue(SCORE_STAT_VIEW, context))

    inject_route(frontend_dir, "ScoreStatView", "ScoreStatView.vue", "/score-stat", "scoreStat")
    inject_menu(frontend_dir, "/score-stat", "Score Stats", "score_stat", "        <RouterLink to=\"/answer-record\">")
    inject_frontend_styles(frontend_dir)
    return generated


def generate_generic_feature(project_dir: Path, plan: FeaturePlan, endpoint_suffix: str = "") -> list[Path]:
    backend_dir = project_dir / "backend"
    frontend_dir = project_dir / "frontend"
    java_root = backend_dir / "src/main/java" / Path(*ROOT_PACKAGE.split("."))
    api = parse_api_focus(plan.api_focus)
    if endpoint_suffix:
        suffix = "/" + endpoint_suffix.strip("/")
        api["spring_path"] = api["spring_path"].rstrip("/") + suffix
        api["frontend_path"] = api["frontend_path"].rstrip("/") + suffix
    class_prefix = pascalize(plan.feature_slug)
    module_name = api_module_name(plan.feature_slug)
    api_name = camelize(plan.feature_slug)
    view_name = f"{class_prefix}View"
    context = {
        "package_name": ROOT_PACKAGE,
        "project_slug": plan.project_slug,
        "feature_slug": plan.feature_slug,
        "api_focus": plan.api_focus,
        "frontend_page": plan.frontend_page or plan.feature,
        "acceptance_check": plan.acceptance_check,
        "class_prefix": class_prefix,
        "module_name": module_name,
        "api_name": api_name,
        "view_name": view_name,
        **api,
    }
    generated = [
        java_root / f"dto/{class_prefix}Request.java",
        java_root / f"dto/{class_prefix}Result.java",
        java_root / f"service/{class_prefix}Service.java",
        java_root / f"service/impl/{class_prefix}ServiceImpl.java",
        java_root / f"controller/{class_prefix}Controller.java",
        frontend_dir / f"src/api/modules/{module_name}.ts",
        frontend_dir / f"src/views/{view_name}.vue",
    ]

    write(generated[0], render(GENERIC_REQUEST_DTO, context))
    write(generated[1], render(GENERIC_RESULT_DTO, context))
    write(generated[2], render(GENERIC_SERVICE, context))
    write(generated[3], render(GENERIC_SERVICE_IMPL, context))
    write(generated[4], render(GENERIC_CONTROLLER, context))
    write(generated[5], render(GENERIC_API, context))
    write(generated[6], render_vue(GENERIC_VIEW, context))
    inject_route(frontend_dir, view_name, f"{view_name}.vue", f"/feature/{plan.feature_slug}", camelize(plan.feature_slug))
    inject_frontend_styles(frontend_dir)
    return generated


def generate(project_slug: str = PROJECT_SLUG, feature_slug: str = FEATURE_SLUG, endpoint_suffix: str = "") -> list[Path]:
    project_dir = GENERATED_DIR / project_slug
    feature_dir = project_dir / "business_features" / feature_slug
    plan = read_feature_plan(feature_dir)
    if plan.project_slug != project_slug or plan.feature_slug != feature_slug:
        raise ValueError(f"Plan mismatch: {plan.project_slug}/{plan.feature_slug}")
    if not project_dir.exists():
        raise FileNotFoundError(f"project directory not found: {project_dir}")
    if project_slug != PROJECT_SLUG:
        return generate_generic_feature(project_dir, plan, endpoint_suffix)
    if feature_slug not in SUPPORTED_FEATURES:
        return generate_generic_feature(project_dir, plan, endpoint_suffix)
    if feature_slug == "paper-composition-validation":
        return generate_paper_composition_validation(project_dir, plan)
    if feature_slug == "exam-lifecycle-states":
        return generate_exam_lifecycle_states(project_dir, plan)
    if feature_slug == "score-dashboard":
        return generate_score_dashboard(project_dir, plan)
    raise NotImplementedError(feature_slug)


def generate_all(project_slug: str = PROJECT_SLUG) -> list[Path]:
    project_dir = GENERATED_DIR / project_slug
    feature_root = project_dir / "business_features"
    endpoint_suffixes: dict[str, str] = {}
    if project_slug == PROJECT_SLUG:
        feature_slugs = [
            "paper-composition-validation",
            "exam-lifecycle-states",
            "score-dashboard",
        ]
    else:
        feature_slugs = sorted(path.name for path in feature_root.iterdir() if path.is_dir())
        seen_api_focus: set[tuple[str, str]] = set()
        for feature_slug in feature_slugs:
            plan = read_feature_plan(feature_root / feature_slug)
            api = parse_api_focus(plan.api_focus)
            key = (api["method"], api["spring_path"])
            if key in seen_api_focus:
                endpoint_suffixes[feature_slug] = api_module_name(feature_slug).replace("_", "-")
            seen_api_focus.add(key)
    generated: list[Path] = []
    for feature_slug in feature_slugs:
        generated.extend(generate(project_slug, feature_slug, endpoint_suffixes.get(feature_slug, "")))
    return generated


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("project_slug", nargs="?", default=PROJECT_SLUG)
    parser.add_argument("--feature-slug", help="Generate one feature instead of all planned features")
    args = parser.parse_args()

    if args.feature_slug:
        generated = generate(args.project_slug, args.feature_slug)
    else:
        generated = generate_all(args.project_slug)
    print(json.dumps({"generated": [str(path) for path in generated]}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
