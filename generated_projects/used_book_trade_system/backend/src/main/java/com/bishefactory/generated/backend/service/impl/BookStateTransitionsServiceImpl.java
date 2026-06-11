package com.bishefactory.generated.backend.service.impl;

import com.bishefactory.generated.backend.dto.BookStateTransitionsRequest;
import com.bishefactory.generated.backend.dto.BookStateTransitionsResult;
import com.bishefactory.generated.backend.service.BookStateTransitionsService;
import java.time.LocalDateTime;
import org.springframework.stereotype.Service;

@Service
public class BookStateTransitionsServiceImpl implements BookStateTransitionsService {

    @Override
    public BookStateTransitionsResult execute(BookStateTransitionsRequest request) {
        BookStateTransitionsResult result = new BookStateTransitionsResult();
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
