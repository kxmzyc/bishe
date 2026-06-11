package com.bishefactory.generated.backend.controller;

import com.bishefactory.generated.backend.common.Result;
import com.bishefactory.generated.backend.dto.ReservationQueueSortedRequest;
import com.bishefactory.generated.backend.dto.ReservationQueueSortedResult;
import com.bishefactory.generated.backend.service.ReservationQueueSortedService;
import java.util.LinkedHashMap;
import java.util.Map;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api")
public class ReservationQueueSortedController {

    private final ReservationQueueSortedService service;

    public ReservationQueueSortedController(ReservationQueueSortedService service) {
        this.service = service;
    }

    @GetMapping("/reservations/queue")
    public Result<ReservationQueueSortedResult> execute(
            @RequestParam Map<String, String> params
    ) {
        ReservationQueueSortedRequest request = new ReservationQueueSortedRequest();
        request.setAction("reservation-queue-sorted");
        request.setParams(params);
        ReservationQueueSortedResult result = service.execute(request);
        if (!result.isAccepted()) {
            return Result.fail(String.join("; ", result.getErrors()));
        }
        return Result.success(result);
    }
}
