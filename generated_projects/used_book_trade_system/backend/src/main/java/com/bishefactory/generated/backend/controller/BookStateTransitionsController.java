package com.bishefactory.generated.backend.controller;

import com.bishefactory.generated.backend.common.Result;
import com.bishefactory.generated.backend.dto.BookStateTransitionsRequest;
import com.bishefactory.generated.backend.dto.BookStateTransitionsResult;
import com.bishefactory.generated.backend.service.BookStateTransitionsService;
import java.util.LinkedHashMap;
import java.util.Map;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api")
public class BookStateTransitionsController {

    private final BookStateTransitionsService service;

    public BookStateTransitionsController(BookStateTransitionsService service) {
        this.service = service;
    }

    @PostMapping("/offers/{id}/accept")
    public Result<BookStateTransitionsResult> execute(
            @PathVariable Long id,
            @RequestBody(required = false) Map<String, Object> payload
    ) {
        BookStateTransitionsRequest request = new BookStateTransitionsRequest();
        request.setAction("book-state-transitions");
        request.setPathId(id);
        request.setPayload(payload == null ? new LinkedHashMap<>() : payload);
        BookStateTransitionsResult result = service.execute(request);
        if (!result.isAccepted()) {
            return Result.fail(String.join("; ", result.getErrors()));
        }
        return Result.success(result);
    }
}
