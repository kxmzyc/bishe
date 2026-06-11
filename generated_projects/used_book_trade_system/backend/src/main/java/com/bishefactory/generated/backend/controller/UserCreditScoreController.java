package com.bishefactory.generated.backend.controller;

import com.bishefactory.generated.backend.common.Result;
import com.bishefactory.generated.backend.dto.UserCreditScoreRequest;
import com.bishefactory.generated.backend.dto.UserCreditScoreResult;
import com.bishefactory.generated.backend.service.UserCreditScoreService;
import java.util.LinkedHashMap;
import java.util.Map;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api")
public class UserCreditScoreController {

    private final UserCreditScoreService service;

    public UserCreditScoreController(UserCreditScoreService service) {
        this.service = service;
    }

    @GetMapping("/users/{id}/credit")
    public Result<UserCreditScoreResult> execute(
            @PathVariable Long id,
            @RequestParam Map<String, String> params
    ) {
        UserCreditScoreRequest request = new UserCreditScoreRequest();
        request.setAction("user-credit-score");
        request.setPathId(id);
        request.setParams(params);
        UserCreditScoreResult result = service.execute(request);
        if (!result.isAccepted()) {
            return Result.fail(String.join("; ", result.getErrors()));
        }
        return Result.success(result);
    }
}
