package com.bishefactory.generated.backend.service.impl;

import com.baomidou.mybatisplus.extension.service.impl.ServiceImpl;
import com.bishefactory.generated.backend.entity.OrderInfo;
import com.bishefactory.generated.backend.mapper.OrderInfoMapper;
import com.bishefactory.generated.backend.service.OrderInfoService;
import org.springframework.stereotype.Service;

@Service
public class OrderInfoServiceImpl extends ServiceImpl<OrderInfoMapper, OrderInfo> implements OrderInfoService {
}
