package com.bishefactory.generated.backend.service.impl;

import com.bishefactory.generated.backend.dto.VisitQueueOrderedRequest;
import com.bishefactory.generated.backend.dto.VisitQueueOrderedResult;
import com.bishefactory.generated.backend.service.HospitalAppointmentDomainService;
import com.bishefactory.generated.backend.service.VisitQueueOrderedService;
import org.springframework.stereotype.Service;

@Service
public class VisitQueueOrderedServiceImpl implements VisitQueueOrderedService {

    private final HospitalAppointmentDomainService domainService;

    public VisitQueueOrderedServiceImpl(HospitalAppointmentDomainService domainService) {
        this.domainService = domainService;
    }

    @Override
    public VisitQueueOrderedResult execute(VisitQueueOrderedRequest request) {
        return domainService.checkIn(request);
    }
}
