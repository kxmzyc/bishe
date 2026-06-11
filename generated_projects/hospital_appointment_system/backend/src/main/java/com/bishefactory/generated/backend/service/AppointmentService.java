package com.bishefactory.generated.backend.service;

import com.baomidou.mybatisplus.extension.service.IService;
import com.bishefactory.generated.backend.dto.AppointmentInventoryControlResult;
import com.bishefactory.generated.backend.entity.Appointment;
import java.util.Map;

public interface AppointmentService extends IService<Appointment> {
    AppointmentInventoryControlResult cancelAppointment(Long id, Map<String, Object> payload);
}
