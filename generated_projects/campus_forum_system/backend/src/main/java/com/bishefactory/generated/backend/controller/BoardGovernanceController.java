package com.bishefactory.generated.backend.controller;

import com.bishefactory.generated.backend.common.Result;
import com.bishefactory.generated.backend.dto.BoardGovernanceRequest;
import com.bishefactory.generated.backend.dto.BoardGovernanceResult;
import com.bishefactory.generated.backend.service.BoardGovernanceService;
import java.util.LinkedHashMap;
import java.util.Map;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api")
public class BoardGovernanceController {

    private final BoardGovernanceService service;

    public BoardGovernanceController(BoardGovernanceService service) {
        this.service = service;
    }

    @PostMapping("/posts/{id}/like")
    public Result<BoardGovernanceResult> execute(
            @PathVariable Long id,
            @RequestBody(required = false) Map<String, Object> payload
    ) {
        BoardGovernanceRequest request = new BoardGovernanceRequest();
        request.setAction("board-governance");
        request.setPathId(id);
        request.setPayload(payload == null ? new LinkedHashMap<>() : payload);
        BoardGovernanceResult result = service.execute(request);
        if (!result.isAccepted()) {
            return Result.fail(String.join("; ", result.getErrors()));
        }
        return Result.success(result);
    }
}
