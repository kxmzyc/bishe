package com.bishefactory.generated.backend.service;

import com.bishefactory.generated.backend.dto.BookStateTransitionsRequest;
import com.bishefactory.generated.backend.dto.BookStateTransitionsResult;

public interface BookStateTransitionsService {
    BookStateTransitionsResult execute(BookStateTransitionsRequest request);
}
