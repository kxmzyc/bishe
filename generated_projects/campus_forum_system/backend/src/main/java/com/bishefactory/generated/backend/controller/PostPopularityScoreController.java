package com.bishefactory.generated.backend.controller;

import com.bishefactory.generated.backend.common.Result;
import com.bishefactory.generated.backend.dto.PostPopularityScoreRequest;
import com.bishefactory.generated.backend.dto.PostPopularityScoreResult;
import com.bishefactory.generated.backend.service.PostPopularityScoreService;
import java.util.LinkedHashMap;
import java.util.Map;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api")
public class PostPopularityScoreController {

    private final PostPopularityScoreService service;

    public PostPopularityScoreController(PostPopularityScoreService service) {
        this.service = service;
    }

    @PostMapping("/posts/{id}/like/post-popularity-score")
    public Result<PostPopularityScoreResult> execute(
            @PathVariable Long id,
            @RequestBody(required = false) Map<String, Object> payload
    ) {
        PostPopularityScoreRequest request = new PostPopularityScoreRequest();
        request.setAction("post-popularity-score");
        request.setPathId(id);
        request.setPayload(payload == null ? new LinkedHashMap<>() : payload);
        PostPopularityScoreResult result = service.execute(request);
        if (!result.isAccepted()) {
            return Result.fail(String.join("; ", result.getErrors()));
        }
        return Result.success(result);
    }
}
