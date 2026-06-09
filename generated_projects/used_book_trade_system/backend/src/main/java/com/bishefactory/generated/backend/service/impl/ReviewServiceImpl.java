package com.bishefactory.generated.backend.service.impl;

import com.baomidou.mybatisplus.extension.service.impl.ServiceImpl;
import com.bishefactory.generated.backend.entity.Review;
import com.bishefactory.generated.backend.mapper.ReviewMapper;
import com.bishefactory.generated.backend.service.ReviewService;
import org.springframework.stereotype.Service;

@Service
public class ReviewServiceImpl extends ServiceImpl<ReviewMapper, Review> implements ReviewService {
}
