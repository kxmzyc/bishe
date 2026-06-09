package com.bishefactory.generated.backend.service.impl;

import com.baomidou.mybatisplus.extension.service.impl.ServiceImpl;
import com.bishefactory.generated.backend.entity.Favorite;
import com.bishefactory.generated.backend.mapper.FavoriteMapper;
import com.bishefactory.generated.backend.service.FavoriteService;
import org.springframework.stereotype.Service;

@Service
public class FavoriteServiceImpl extends ServiceImpl<FavoriteMapper, Favorite> implements FavoriteService {
}
